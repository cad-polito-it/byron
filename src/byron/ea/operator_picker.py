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

# NOTE[GX]: Required for Python 3.13 compatibility (26-dec-2026)
from __future__ import annotations

__all__ = ['OperatorPicker']

from collections import deque
from collections.abc import Callable, Sequence
from dataclasses import dataclass, field
from math import ceil, exp, inf, log, sqrt
from typing import Any, Self

from rich import box
from rich.table import Table

from byron import logging as byron_logging
from byron.classes.jsonable import Jsonable
from byron.global_symbols import PARANOIA_VALUE_ERROR
from byron.randy import rrandom
from byron.registry import match_operators, operator_key

# an effective count below this is no history at all
_NEGLIGIBLE = 1e-6

# the counters of `Statistics` the picker follows
_COUNTERS = ('calls', 'aborts', 'successes', 'failures')

# how much the working operators are flattened toward uniform, at each pick
# of an outage: from none to all in 50 picks
_FLATTEN_STEP = 0.02


@dataclass(slots=True)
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

    # (Any: a genetic operator, a function with `stats` and a name)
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

    @property
    def working(self) -> bool:
        """True once the operator has given offspring, i.e., not only aborts."""
        return self.operator.stats.calls > self.operator.stats.aborts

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
    are the operators. The picks are biased random: the bandit gives the
    probability of each operator, and the operator is drawn with it. Each
    call of an operator is a pull, with one outcome: abort, when the operator
    gives no valid offspring; or, once the offspring are evaluated, success,
    failure or neutral (see `Individual.fitness`).
    Aborts are a health signal, kept out of the utility:

    - The safety layer is a circuit breaker per operator, only for the
      operators that have never given offspring: one that has worked at
      least once is never quarantined, since its aborts are bad luck, e.g., a
      mutation that happens to change nothing. An operator is quarantined
      after `max_consecutive_aborts` aborts in a row, or when
      more than `max_abort_rate` of its last `abort_window` calls aborted
      (with at least `min_abort_samples` of them). The quarantine lasts
      `cooldown_steps * backoff_multiplier ** strike` calls, at most
      `max_cooldown_steps`, where `strike` counts the previous quarantines,
      and it clears the utility statistics of the operator. When every
      operator is quarantined, the one whose quarantine ends first is probed.
      A global window of the last `global_window` calls of the operators
      that have given offspring detects an outage, when at least
      `global_max_abort_rate` of them aborted: it is logged at DEBUG, and at
      INFO only when the rate reaches a level that starts at
      `global_max_abort_rate` and gets closer to 1 after each report, e.g.,
      0.9, then 0.99. During an outage the picker
      routes to `fallback_arm`, if given. Otherwise, as long as the outage
      lasts, the probabilities of the operators that have given offspring are
      slowly flattened toward uniform, so that all of them are tried more and
      more; those of the operators with only aborts are left untouched. The
      calls of the operators with only aborts are left out of the window,
      since in Byron many operators cannot apply to a grammar at all, e.g.,
      the crossovers of macro bunches.
    - The adaptation layer is a discounted UCB over the non-abort outcomes.
      Each resolved outcome discounts the previous statistics of its operator
      by `gamma`, for a memory of about ``1 / (1 - gamma)`` calls, and adds
      the utility of the outcome, from `utilities`. Among the operators not
      in quarantine, one not tried since its last quarantine is picked first;
      otherwise the probability of each is the softmax, at `temperature`, of
      its index ``S / N + c * sqrt(ln(max(sum N, 2)) / N)``.

    Outcomes come late: aborts as soon as the operator returns, the others
    at the end of the generation, in `update`. Within a generation, the calls
    whose outcome is pending count in ``N``, and an operator whose offspring
    are all pending has the highest utility as its mean, so that the picks
    are spread rather than repeated. An operator whose calls all aborted has
    no evidence of utility: its mean is the lowest utility and its ``N`` the
    number of its calls, so that it is retried less and less often until its
    circuit breaker trips. The picker follows the global `stats` of the
    operators: calls made outside the picker count as well. Picking draws one
    random number from `rrandom`, unless there is no choice, e.g., one
    operator is left, so the picks belong to the seeded run.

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
    temperature : float, optional
        The temperature of the softmax that turns the indices into
        probabilities: the lower, the more the best operator is preferred.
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
        temperature: float = 0.2,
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
        assert temperature > 0, (
            f"{PARANOIA_VALUE_ERROR}: invalid temperature {temperature!r}: expected a positive value"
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
        self._temperature = temperature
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
        # the abort rate at the last pick, and the one to be reported
        self._abort_rate = 0.0
        self._report_level = global_max_abort_rate
        # how much the working operators are flattened toward uniform
        self._flatten = 0.0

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
        rate = 0.0
        if len(self._global) >= self._global_min_samples:
            rate = sum(self._global) / len(self._global)
        outage = rate >= self._global_max_abort_rate
        # NOTE[GX]: outages are logged at DEBUG; at INFO only when the rate
        # reaches a level that rises at each report: with a threshold of 0.9,
        # 0.9 the first time, 0.99 the second, and so on (25-dec-2026)
        report = outage and rate >= self._report_level > self._abort_rate
        if report or (outage and not self._outage):
            log = byron_logging.info if report else byron_logging.debug
            log(
                "OperatorPicker: %d of the last %d calls aborted: expected fewer than %.0f%%"
                + " — every operator seems to fail, e.g., because the population converged",
                sum(self._global),
                len(self._global),
                100 * self._global_max_abort_rate,
            )
        if report:
            self._report_level = 1 - (1 - self._report_level) * (1 - self._global_max_abort_rate)
        if self._outage and not outage:
            byron_logging.debug("OperatorPicker: the operators no longer abort in bulk")
            self._flatten = 0.0
        self._outage = outage
        self._abort_rate = rate
        if outage:
            # NOTE[GX]: during an outage the probabilities of the working
            # operators slowly grow toward uniform (22-dec-2026)
            self._flatten = min(1.0, self._flatten + _FLATTEN_STEP)

        # NOTE[GX]: the distribution is a method of its own, to show it in
        # `table`; one entry means no choice, so no draw (22-dec-2026)
        distribution = self._distribution()
        if len(distribution) == 1:
            return next(iter(distribution))
        return rrandom.weighted_choice(list(distribution), list(distribution.values()))

    def _distribution(self) -> dict[int, float]:
        """The probability of each operator to be picked next, as a dict.

        The operators left out, e.g., those in quarantine, have none. It draws
        no random number: a single entry, with probability 1, is a pick that
        needs none, i.e., the fallback of an outage, the probe of a picker
        with every operator quarantined, an operator not tried yet or the
        only candidate; otherwise the probabilities of `_weights`.
        """
        if self._outage and self._fallback is not None:
            return {self._fallback: 1.0}
        candidates = [k for k, arm in enumerate(self._arms) if self._t >= arm.until]
        if not candidates:
            # every operator is quarantined: probe the one released first
            return {min(range(len(self._arms)), key=lambda k: self._arms[k].until): 1.0}
        for k in candidates:
            if self._arms[k].tries == 0:
                return {k: 1.0}
        if len(candidates) == 1:
            return {candidates[0]: 1.0}
        return self._weights(candidates)

    def _indices(self, candidates: list[int]) -> dict[int, float]:
        """The UCB index of each candidate, which must have been tried."""
        estimates = {k: self._estimate(k) for k in candidates}
        log_total = log(max(sum(count for _, count in estimates.values()), 2))
        return {k: mean + self._exploration * sqrt(log_total / count) for k, (mean, count) in estimates.items()}

    def _weights(self, candidates: list[int]) -> dict[int, float]:
        """The probability of each candidate to be picked, as a dict.

        The softmax of the indices of the tried operators; in an outage, the
        working ones are then flattened toward uniform, keeping their total
        probability, while the others are left as they are.
        """
        indices = self._indices(candidates)
        top = max(indices.values())
        raw = {k: exp((index - top) / self._temperature) for k, index in indices.items()}
        total = sum(raw.values())
        weights = {k: w / total for k, w in raw.items()}
        working = [k for k in candidates if self._arms[k].working]
        if working and self._flatten > 0:
            share = sum(weights[k] for k in working) / len(working)
            for k in working:
                weights[k] = (1 - self._flatten) * weights[k] + self._flatten * share
        return weights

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
        if arm.working:
            # NOTE[GX]: an operator that gave offspring once is never
            # quarantined, its aborts are random (22-dec-2026)
            return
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
            "OperatorPicker: %s disabled for %d calls (strike %d)",
            arm.operator.__name__,
            cooldown,
            arm.strike,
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

    def table(self, inactive: bool = False) -> Table:
        """The probability and the index of each operator, as a Rich table.

        One row per operator, in the order of the picker. The probability is
        that of the next pick, as `_select` would use it; the index is the
        discounted UCB index, a dash for the operators in quarantine or not
        tried yet. Operators that cannot be picked, e.g., those in quarantine,
        are left out unless `inactive` is true, and then they are dimmed.

        Parameters
        ----------
        inactive : bool, default False
            Show also the operators that cannot be picked (probability 0).

        Returns
        -------
        Table
            The table, to print with a Rich console.
        """
        # NOTE[GX]: show the internal status of the picker, without the
        # inactive operators unless asked (22-dec-2026)
        distribution = self._distribution()
        tried = [k for k, arm in enumerate(self._arms) if self._t >= arm.until and arm.tries > 0]
        indices = self._indices(tried) if tried else dict()
        table = Table(title="Operator Picker", title_style='bold', box=box.SQUARE)
        table.add_column("Operator", no_wrap=True)
        table.add_column("Probability", justify='right')
        table.add_column("Index", justify='right')
        for k, arm in enumerate(self._arms):
            probability = distribution.get(k, 0.0)
            if not probability and not inactive:
                continue
            table.add_row(
                arm.operator.__name__,
                f'{100 * probability:.1f}%',
                f'{indices[k]:.3f}' if k in indices else '–',
                style=None if probability else 'dim',
            )
        return table

    @staticmethod
    def init_to_json(init: dict | None) -> dict:
        """The arguments of a picker as JSON-able data.

        The `fallback_arm` operator becomes its key; the other arguments are
        numbers. Saved in the population, they spare the user from giving
        them again.
        """
        # NOTE[GX]: the arguments are saved with the population (22-dec-2026)
        data = dict(init or dict())
        if data.get('fallback_arm') is not None:
            data['fallback_arm'] = operator_key(data['fallback_arm'])
        return data

    @staticmethod
    def init_from_json(operators: Sequence[Any], data: dict) -> dict:
        """The arguments of a picker saved by `init_to_json`.

        The key of the `fallback_arm` becomes its operator again, among
        `operators`; it is dropped if it is not there anymore.
        """
        init = dict(data)
        if 'fallback_arm' in init:
            key = init.pop('fallback_arm')
            fallback = match_operators([key], operators).get(key)
            if fallback is not None:
                init['fallback_arm'] = fallback
        return init

    @classmethod
    def from_saved(cls, operators: Sequence[Any], init: dict, state: dict) -> Self:
        """A picker made of the arguments and the state that were saved.

        Parameters
        ----------
        operators : list of Callable
            The genetic operators; a `fallback_arm` that is not among them is
            ignored.
        init : dict
            The arguments, as given by `init_to_json`.
        state : dict
            The state, as given by `to_json`.
        """
        picker = cls(operators, **cls.init_from_json(operators, init))
        picker.from_json(state)
        return picker

    def to_json(self) -> dict:
        """The internal state, as JSON-able data, to resume a run."""
        return {
            't': self._t,
            'global': list(self._global),
            'last': None if self._last is None else operator_key(self._arms[self._last].operator),
            'outage': self._outage,
            'abort_rate': self._abort_rate,
            'report_level': self._report_level,
            'flatten': self._flatten,
            'arms': {
                operator_key(arm.operator): {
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
        operators = [arm.operator for arm in self._arms]
        last = match_operators([data['last']], operators).get(data['last'])
        self._last = None if last is None else operators.index(last)
        self._outage = data['outage']
        self._abort_rate = data.get('abort_rate', 0.0)
        self._report_level = data.get('report_level', self._global_max_abort_rate)
        self._flatten = data.get('flatten', 0.0)
        arms = {op: data['arms'][key] for key, op in match_operators(data['arms'], operators).items()}
        for arm in self._arms:
            saved = arms.get(arm.operator)
            if saved is None:
                # a new operator starts fresh
                continue
            arm.n, arm.s, arm.hist = saved['n'], saved['s'], list(saved['hist'])
            arm.pending, arm.tries, arm.streak = saved['pending'], saved['tries'], saved['streak']
            arm.window.clear()
            arm.window.extend(saved['window'])
            arm.until, arm.strike = saved['until'], saved['strike']
            arm.seen = dict(saved['seen'])
