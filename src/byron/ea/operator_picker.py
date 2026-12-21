###################################|###|####################################
#   _____                          |   |                                   #
#  |  __ \--.--.----.-----.-----.  |===|  This file is part of Byron, an   #
#  |  __ <  |  |   _|  _  |     |  |___|  evolutionary source-code fuzzer. #
#  |____/ ___  |__| |_____|__|__|   ).(   Version 0.8a2 "Don Juan"         #
#        |_____|                    \|/                                    #
#################################### ' #####################################

# Copyright 2023-26 Giovanni Squillero and Alberto Tonda
#
# Licensed under the Apache License, Version 2.0 (the "License");
# you may not use this file except in compliance with the License.
# You may obtain a copy of the License at:
#
#     http://www.apache.org/licenses/LICENSE-2.0
#
# Unless required by applicable law or agreed to in writing, software
# distributed under the License is distributed on an "AS IS" BASIS, WITHOUT
# WARRANTIES OR CONDITIONS OF ANY KIND, either express or implied.
#
# See the License for the specific language governing permissions and
# limitations under the License.

# =[ HISTORY ]===============================================================
# v1 / December 2026 / Claude Code (CC)

__all__ = ['OperatorPicker']

from collections import deque
from collections.abc import Callable, Sequence
from dataclasses import dataclass, field
from math import ceil, inf, log, sqrt
from typing import Any

from byron import logging as byron_logging
from byron.classes.jsonable import Jsonable
from byron.global_symbols import PARANOIA_VALUE_ERROR

# an effective count below this is no history at all
_NEGLIGIBLE = 1e-6

# the counters of `Statistics` the picker follows
_COUNTERS = ('calls', 'aborts', 'successes', 'failures')


@dataclass
class _Arm:
    """The state of one operator in the picker.

    `n`, `s` and `hist` are the discounted count, utility sum and histogram
    (failure, neutral, success) of the resolved non-abort calls; `pending`
    counts the non-abort calls whose outcome is not known yet; `tries`
    counts the calls since the last quarantine, aborts included. `streak`,
    `window`, `until` and `strike` are the circuit breaker: consecutive
    aborts, the last calls (True for an abort), the pull at which the
    quarantine ends, and the number of quarantines so far. `seen` is the
    last snapshot of the statistics.
    """

    # (Any: a genetic operator, a function with `stats` and `__name__`)
    operator: Any
    window: deque
    n: float = 0.0
    s: float = 0.0
    hist: list[float] = field(default_factory=lambda: [0.0, 0.0, 0.0])
    pending: int = 0
    tries: int = 0
    streak: int = 0
    until: int = 0
    strike: int = 0
    seen: dict[str, int] = field(default_factory=dict)

    def take_snapshot(self, *counters: str) -> dict[str, int]:
        """Updates the snapshot of the counters, and returns their deltas."""
        deltas = dict()
        for key in counters:
            value = getattr(self.operator.stats, key)
            # a reset of the statistics leaves nothing to observe
            deltas[key] = max(0, value - self.seen.get(key, 0))
            self.seen[key] = value
        return deltas


class OperatorPicker(Jsonable):
    r"""Picks the genetic operators with a dynamic outcome bandit (DMAB).

    A two-layer policy for a non-stationary multi-armed bandit, whose arms
    are the operators. Each call of an operator is a pull, with one outcome:
    abort, when the operator gives no valid offspring; or, once the offspring
    are evaluated, success, failure or neutral (see `Individual.fitness`).
    Aborts are a health signal, kept out of the utility:

    - The safety layer is a circuit breaker per operator. An operator is
      quarantined after `max_consecutive_aborts` aborts in a row, or when
      more than `max_abort_rate` of its last `abort_window` calls aborted
      (with at least `min_abort_samples` of them). The quarantine lasts
      `cooldown_steps * backoff_multiplier ** strike` calls, at most
      `max_cooldown_steps`, where `strike` counts the previous quarantines,
      and it clears the utility statistics of the operator. When every
      operator is quarantined, the one whose quarantine ends first is probed.
      A global window of the last `global_window` calls of the operators
      that have given offspring detects an outage, when at least
      `global_max_abort_rate` of them aborted: it is logged, and the picker
      routes to `fallback_arm`, if given. The calls of the operators with
      only aborts are left out, since in Byron many operators cannot apply
      to a grammar at all, e.g., the crossovers of macro bunches.
    - The adaptation layer is a discounted UCB over the non-abort outcomes.
      Each resolved outcome discounts the previous statistics of its operator
      by `gamma`, for a memory of about ``1 / (1 - gamma)`` calls, and adds
      the utility of the outcome, from `utilities`. Among the operators not
      in quarantine, one not tried since its last quarantine is picked first;
      otherwise the one with the highest
      ``S / N + c * sqrt(ln(max(sum N, 2)) / N)``.

    Outcomes come late: aborts as soon as the operator returns, the others
    at the end of the generation, in `update`. Within a generation, the calls
    whose outcome is pending count in ``N``, and an operator whose offspring
    are all pending has the highest utility as its mean, so that the picks
    are spread rather than repeated. An operator whose calls all aborted has
    no evidence of utility: its mean is the lowest utility and its ``N`` the
    number of its calls, so that it is retried less and less often until its
    circuit breaker trips. The picker follows the global `stats` of the
    operators: calls made outside the picker count as well. Picking draws no
    random numbers: ties go to the first operator, in the given order.

    Parameters
    ----------
    operators : list of Callable
        The genetic operators, in a stable order.
    utilities : sequence of float, optional
        The utilities of a failure, a neutral call and a success.
    gamma : float, optional
        The discount factor, in (0, 1]; 1 means no forgetting.
    exploration : float, optional
        The weight ``c`` of the exploration bonus.
    max_consecutive_aborts, abort_window, min_abort_samples : int, optional
        The streak and the window of the per-operator circuit breaker.
    max_abort_rate : float, optional
        The abort rate of the window above which an operator is quarantined.
    cooldown_steps, max_cooldown_steps : int, optional
        The first and the longest quarantine, in calls.
    backoff_multiplier : float, optional
        The growth of the quarantine at each new one.
    global_window, global_min_samples : int, optional
        The window, and its minimum size, of the outage guard.
    global_max_abort_rate : float, optional
        The abort rate of the global window that signals an outage.
    fallback_arm : Callable or None, optional
        The operator picked during an outage; None to only log it.

    References
    ----------
    A. Garivier and E. Moulines, "On Upper-Confidence Bound Policies for
    Non-Stationary Bandit Problems," ALT 2011, arXiv:0805.3415.

    M. T. Nygard, "Release It!," the circuit breaker pattern.
    """

    def __init__(
        self,
        operators: Sequence[Callable],
        *,
        utilities: Sequence[float] = (0.0, 0.5, 1.0),
        gamma: float = 0.98,
        exploration: float = 1.0,
        max_consecutive_aborts: int = 3,
        abort_window: int = 20,
        min_abort_samples: int = 10,
        max_abort_rate: float = 0.9,
        cooldown_steps: int = 20,
        backoff_multiplier: float = 4.0,
        max_cooldown_steps: int = 640,
        global_window: int = 50,
        global_min_samples: int = 20,
        global_max_abort_rate: float = 0.9,
        fallback_arm: Callable | None = None,
    ) -> None:
        assert len(operators) > 0, f"{PARANOIA_VALUE_ERROR}: no operators: expected at least one"
        assert len(utilities) == 3, (
            f"{PARANOIA_VALUE_ERROR}: invalid utilities {utilities!r}"
            + ": expected three values, for failure, neutral and success"
        )
        assert 0 < gamma <= 1, f"{PARANOIA_VALUE_ERROR}: invalid gamma {gamma!r}: expected a value in (0, 1]"
        assert exploration >= 0, (
            f"{PARANOIA_VALUE_ERROR}: invalid exploration {exploration!r}: expected a non-negative value"
        )
        assert all(v >= 1 for v in (max_consecutive_aborts, abort_window, min_abort_samples, cooldown_steps)), (
            f"{PARANOIA_VALUE_ERROR}: invalid circuit breaker"
            + f" ({max_consecutive_aborts!r}, {abort_window!r}, {min_abort_samples!r}, {cooldown_steps!r})"
            + ": expected positive integers"
        )
        assert min_abort_samples <= abort_window, (
            f"{PARANOIA_VALUE_ERROR}: min_abort_samples {min_abort_samples!r}"
            + f": expected at most abort_window ({abort_window!r}) — the window would never be judged"
        )
        assert cooldown_steps <= max_cooldown_steps, (
            f"{PARANOIA_VALUE_ERROR}: max_cooldown_steps {max_cooldown_steps!r}"
            + f": expected at least cooldown_steps ({cooldown_steps!r})"
        )
        assert backoff_multiplier >= 1, (
            f"{PARANOIA_VALUE_ERROR}: invalid backoff_multiplier {backoff_multiplier!r}: expected at least 1"
        )
        assert 1 <= global_min_samples <= global_window, (
            f"{PARANOIA_VALUE_ERROR}: invalid global_min_samples {global_min_samples!r}"
            + f": expected a value in [1, global_window] ([1, {global_window!r}])"
        )
        assert all(0 < r <= 1 for r in (max_abort_rate, global_max_abort_rate)), (
            f"{PARANOIA_VALUE_ERROR}: invalid abort rates ({max_abort_rate!r}, {global_max_abort_rate!r})"
            + ": expected values in (0, 1]"
        )
        assert fallback_arm is None or fallback_arm in operators, (
            f"{PARANOIA_VALUE_ERROR}: fallback_arm {fallback_arm!r}: expected one of the operators"
        )

        self._utilities = tuple(float(u) for u in utilities)
        self._gamma = gamma
        self._exploration = exploration
        self._max_consecutive_aborts = max_consecutive_aborts
        self._min_abort_samples = min_abort_samples
        self._max_abort_rate = max_abort_rate
        self._cooldown_steps = cooldown_steps
        # a float, so that a huge power overflows instead of growing forever
        self._backoff_multiplier = float(backoff_multiplier)
        self._max_cooldown_steps = max_cooldown_steps
        self._global_min_samples = global_min_samples
        self._global_max_abort_rate = global_max_abort_rate
        self._fallback = None if fallback_arm is None else list(operators).index(fallback_arm)

        self._arms = [_Arm(o, deque(maxlen=abort_window)) for o in operators]
        for arm in self._arms:
            arm.take_snapshot(*_COUNTERS)
        self._global = deque(maxlen=global_window)
        self._t = 0
        self._last = None
        self._outage = False

    @property
    def operators(self) -> list[Callable]:
        """The operators, in the order of the picker."""
        return [arm.operator for arm in self._arms]

    def pick(self) -> Callable:
        """Observes the outcome of the last call, and picks an operator."""
        if self._last is not None:
            self._observe_calls(self._last)
        self._last = self._select()
        return self._arms[self._last].operator

    def update(self) -> None:
        """Resolves the outcomes of the calls, at the end of a generation.

        It must be called after the offspring are evaluated: their fitness
        gives the successes and the failures of the calls.
        """
        for k in range(len(self._arms)):
            self._observe_calls(k)
        for k, arm in enumerate(self._arms):
            deltas = arm.take_snapshot('successes', 'failures')
            if arm.pending == 0:
                # e.g., the operator was quarantined: its old outcomes go
                continue
            successes, failures = deltas['successes'], deltas['failures']
            self._observe_outcomes(k, failures, max(0, arm.pending - successes - failures), successes)
            arm.pending = 0
        self._last = None

    def _select(self) -> int:
        """Selects the next operator, as an index."""
        outage = len(self._global) >= self._global_min_samples and (
            sum(self._global) / len(self._global) >= self._global_max_abort_rate
        )
        if outage != self._outage:
            self._outage = outage
            if outage:
                byron_logging.warning(
                    "OperatorPicker: %d of the last %d calls aborted: expected fewer than %.0f%%"
                    + " — every operator seems to fail, e.g., because the population converged",
                    sum(self._global),
                    len(self._global),
                    100 * self._global_max_abort_rate,
                )
            else:
                byron_logging.info("OperatorPicker: the operators no longer abort in bulk")
        if outage and self._fallback is not None:
            return self._fallback

        candidates = [k for k, arm in enumerate(self._arms) if self._t >= arm.until]
        if not candidates:
            # every operator is quarantined: probe the one released first
            return min(range(len(self._arms)), key=lambda k: self._arms[k].until)
        for k in candidates:
            if self._arms[k].tries == 0:
                return k

        estimates = {k: self._estimate(k) for k in candidates}
        log_total = log(max(sum(count for _, count in estimates.values()), 2))

        def index(k: int) -> float:
            mean, count = estimates[k]
            return mean + self._exploration * sqrt(log_total / count)

        # max keeps the first of equal values
        return max(candidates, key=index)

    def _estimate(self, k: int) -> tuple[float, float]:
        """The mean utility and the effective count of a tried operator."""
        arm = self._arms[k]
        if arm.n + arm.pending < _NEGLIGIBLE:
            # only aborts: no evidence of utility
            return min(self._utilities), arm.tries
        if arm.n < _NEGLIGIBLE:
            # offspring, all pending: the most optimistic mean
            return max(self._utilities), arm.pending
        return arm.s / arm.n, arm.n + arm.pending

    def _observe_calls(self, k: int) -> None:
        """Observes the calls of an operator since the last snapshot."""
        deltas = self._arms[k].take_snapshot('calls', 'aborts')
        aborts = min(deltas['aborts'], deltas['calls'])
        # one call since the last pick, normally; the order of more is lost
        for _ in range(deltas['calls'] - aborts):
            self._observe_pull(k, aborted=False)
        for _ in range(aborts):
            self._observe_pull(k, aborted=True)

    def _observe_pull(self, k: int, *, aborted: bool) -> None:
        """Observes one call of an operator, and trips its breaker."""
        arm = self._arms[k]
        if arm.n + arm.pending >= _NEGLIGIBLE:
            # an operator that has given offspring, see the outage guard
            self._global.append(aborted)
        self._t += 1
        arm.tries += 1
        arm.window.append(aborted)
        if not aborted:
            arm.streak = 0
            arm.pending += 1
            return
        arm.streak += 1
        too_many = len(arm.window) >= self._min_abort_samples and (
            sum(arm.window) / len(arm.window) > self._max_abort_rate
        )
        if arm.streak >= self._max_consecutive_aborts or too_many:
            self._quarantine(k)

    def _quarantine(self, k: int) -> None:
        """Quarantines an operator, with exponential backoff."""
        arm = self._arms[k]
        try:
            cooldown = self._cooldown_steps * self._backoff_multiplier**arm.strike
        except OverflowError:
            cooldown = inf
        cooldown = ceil(min(cooldown, self._max_cooldown_steps))
        arm.until = self._t + cooldown
        arm.strike += 1
        # a repaired operator starts from a clean slate; the streak stays,
        # so that one more abort reopens the breaker at once
        arm.n, arm.s, arm.hist, arm.pending, arm.tries = 0.0, 0.0, [0.0, 0.0, 0.0], 0, 0
        arm.window.clear()
        byron_logging.debug(
            "OperatorPicker: %s quarantined for %d calls (strike %d)", arm.operator.__name__, cooldown, arm.strike
        )

    def _observe_outcomes(self, k: int, failures: int, neutral: int, successes: int) -> None:
        """Adds a batch of resolved outcomes to the statistics of an operator.

        A batch of m outcomes counts as m discounted observations, each at the
        mean utility of the batch: the expectation over all their orderings.
        """
        m = failures + neutral + successes
        if m == 0:
            return
        arm = self._arms[k]
        decay = self._gamma**m
        weight = m if self._gamma == 1 else (1 - decay) / (1 - self._gamma)
        fractions = (failures / m, neutral / m, successes / m)
        arm.n = decay * arm.n + weight
        arm.s = decay * arm.s + weight * sum(u * f for u, f in zip(self._utilities, fractions))
        arm.hist = [decay * h + weight * f for h, f in zip(arm.hist, fractions)]

    def to_json(self) -> dict:
        """The internal state, as JSON-able data, to resume a run."""
        return {
            't': self._t,
            'global': list(self._global),
            'last': None if self._last is None else self._arms[self._last].operator.__name__,
            'outage': self._outage,
            'arms': {
                arm.operator.__name__: {
                    'n': arm.n,
                    's': arm.s,
                    'hist': list(arm.hist),
                    'pending': arm.pending,
                    'tries': arm.tries,
                    'streak': arm.streak,
                    'window': list(arm.window),
                    'until': arm.until,
                    'strike': arm.strike,
                    'seen': dict(arm.seen),
                }
                for arm in self._arms
            },
        }

    def from_json(self, data: dict) -> None:
        """Restores the state; operators no longer present are ignored."""
        self._t = data['t']
        self._global.clear()
        self._global.extend(data['global'])
        names = [arm.operator.__name__ for arm in self._arms]
        self._last = names.index(data['last']) if data['last'] in names else None
        self._outage = data['outage']
        for arm in self._arms:
            saved = data['arms'].get(arm.operator.__name__)
            if saved is None:
                # a new operator starts fresh
                continue
            arm.n, arm.s, arm.hist = saved['n'], saved['s'], list(saved['hist'])
            arm.pending, arm.tries, arm.streak = saved['pending'], saved['tries'], saved['streak']
            arm.window.clear()
            arm.window.extend(saved['window'])
            arm.until, arm.strike = saved['until'], saved['strike']
            arm.seen = dict(saved['seen'])
