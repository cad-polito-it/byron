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

__all__ = ['ParameterPicker']

import unicodedata
from collections import deque

from byron.classes.jsonable import Jsonable
from byron.classes.population import Population
from byron.global_symbols import PARANOIA_VALUE_ERROR

# the parameters, also the keys of the JSON state
_PARAMETERS = ('mu', 'lambda_', 'strength', 'tournament_size', 'max_generation')

# the other names of the parameters: the Greek letters, as in the literature,
# and `lambda`, without the underscore that the Python keyword imposes
# NOTE[GX]: `lambda` is an alias of `lambda_` too (25-dec-2026)
_ALIASES = {'μ': 'mu', 'λ': 'lambda_', 'lambda': 'lambda_'}

# the 1/5 success rule: the rate of successful calls that keeps the strength,
# and the factor by which the strength grows above it, or shrinks below it,
# within the limits
_SUCCESS_RATE = 1 / 5
_STRENGTH_STEP = 1.05
_STRENGTH_MIN, _STRENGTH_MAX = 0.001, 0.999

# the number of generations over which the rate of success is measured
ERA = 10


class ParameterPicker(Jsonable):
    """Picks the parameters of an EA, generation by generation.

    The EA asks the picker for each value when it needs it, and calls
    `update` at the end of each generation, so that a picker may adapt the
    values to the population. In this version only `strength` adapts, with
    the 1/5 success rule measured over the last `ERA` generations; the other
    values, `max_generation` included, are constants.

    Parameters
    ----------
    mu : int, optional
        The size of the population.
    lambda_ : int, optional
        The number of operator calls of each generation that create
        something: the operators that abort are redrawn, and `update` is told
        how many calls it took.
    strength : float, optional
        The initial strength of the mutations, in (0, 1].
    tournament_size : float, optional
        The number of contenders in the tournament that selects each parent;
        a fractional part is the probability of one more.
    max_generation : int or None, optional
        The number of generations after which the run stops: `None` for no
        limit, 0 to stop right after the initialization, 1 after the first
        generation, and so on. It is never changed by `update`.
    """

    def __init__(
        self,
        *,
        mu: int = 10,
        lambda_: int = 20,
        strength: float = 0.5,
        tournament_size: float = 2,
        max_generation: int | None = 100,
    ) -> None:
        self._values = dict()
        # the operator calls, aborts and successes of the last generation,
        # see `update`
        self.calls = 0
        self.aborts = 0
        self.successes = 0
        # the (successes, lambda_) of the last ERA generations, not part of
        # the state: a resumed run measures a new era
        self._era = deque(maxlen=ERA)
        self.from_json(
            {
                'mu': mu,
                'lambda_': lambda_,
                'strength': strength,
                'tournament_size': tournament_size,
                'max_generation': max_generation,
            }
        )

    @staticmethod
    def canonical(data: dict) -> dict:
        """Gives the keys of a dictionary of values their canonical names.

        The Greek letters `μ` and `λ` are aliases of `mu` and `lambda_`, and so
        is `lambda` of the latter; the
        micro sign `µ`, which looks the same as `μ`, is accepted too (the
        keys are NFKC-normalized, as Python does with identifiers). The other
        keys are left as they are, so that unknown names are still reported
        by the caller.

        Parameters
        ----------
        data : dict
            The values, by name.

        Returns
        -------
        dict
            A new dictionary with the canonical names.

        Raises
        ------
        TypeError
            If a value is given twice, e.g., as both `mu` and `μ`.
        """
        result = dict()
        for key, value in data.items():
            name = _ALIASES.get(unicodedata.normalize('NFKC', key), key) if isinstance(key, str) else key
            if name in result:
                raise TypeError(
                    f"Parameter {name!r} given twice: expected only one of its names"
                    + " — hint: 'μ' is an alias of 'mu', and 'λ' and 'lambda' of 'lambda_'"
                )
            result[name] = value
        return result

    @property
    def mu(self) -> int:
        """The size of the population."""
        return self._values['mu']

    @property
    def lambda_(self) -> int:
        """The operator calls of the generation that create something."""
        return self._values['lambda_']

    @property
    def strength(self) -> float:
        """The strength of the mutations."""
        return self._values['strength']

    @property
    def tournament_size(self) -> float:
        """The number of contenders in a tournament."""
        return self._values['tournament_size']

    @property
    def max_generation(self) -> int | None:
        """The generation after which the run stops, `None` for no limit, 0 for
        none.
        """
        return self._values['max_generation']

    def update(self, population: Population, *, calls: int = 0, aborts: int = 0, successes: int = 0) -> None:
        """Observes the generation that ends, to adapt the values.

        It keeps `calls`, `aborts` and `successes`, the operator calls it
        took to make `lambda_` of them work, how many aborted and how many
        gave an offspring better than all its parents, as the statistics of
        the generation (they are not part of the state). Then it applies the
        1/5 success rule to `strength`, over the last `ERA` generations: once
        `ERA` of them are known, if more than a fifth of the calls that
        worked succeeded, the strength grows by 5%, up to 0.999; if fewer, it
        shrinks by 5%, down to 0.001. A generation with no calls, e.g., the
        first, is not counted.
        """
        # NOTE[GX]: lambda_ counts the calls that work, so the aborted ones,
        # redrawn by the EA, would be lost; the picker keeps them (22-dec-2026)
        self.calls, self.aborts, self.successes = calls, aborts, successes
        # NOTE[GX]: the strength follows the 1/5 success rule, measured over
        # the last ERA generations, and only once they are known (22-dec-2026)
        if calls == 0:
            return
        self._era.append((successes, self.lambda_))
        if len(self._era) < ERA:
            return
        rate = sum(s for s, _ in self._era) / sum(n for _, n in self._era)
        if rate > _SUCCESS_RATE:
            self._values['strength'] = min(_STRENGTH_MAX, self.strength * _STRENGTH_STEP)
        elif rate < _SUCCESS_RATE:
            self._values['strength'] = max(_STRENGTH_MIN, self.strength / _STRENGTH_STEP)

    def to_json(self) -> dict:
        """The values, as JSON-able data."""
        return dict(self._values)

    def from_json(self, data: dict) -> None:
        """Sets the values given, and keeps the others.

        The names are canonicalized first, see `canonical`: `μ`, `λ` and
        `lambda` are valid aliases of `mu` and `lambda_`.
        """
        data = self.canonical(data)
        assert set(data) <= set(_PARAMETERS), (
            f"{PARANOIA_VALUE_ERROR}: unknown parameters {sorted(set(data) - set(_PARAMETERS))!r}"
            + f": expected some of {list(_PARAMETERS)!r}"
        )
        values = self._values | data
        assert isinstance(values['mu'], int) and values['mu'] >= 1, (
            f"{PARANOIA_VALUE_ERROR}: invalid mu {values['mu']!r}: expected a positive integer"
        )
        assert isinstance(values['lambda_'], int) and values['lambda_'] >= 1, (
            f"{PARANOIA_VALUE_ERROR}: invalid lambda_ {values['lambda_']!r}: expected a positive integer"
        )
        assert 0 < values['strength'] <= 1, (
            f"{PARANOIA_VALUE_ERROR}: invalid strength {values['strength']!r}: expected a value in (0, 1]"
        )
        assert values['max_generation'] is None or (
            isinstance(values['max_generation'], int) and values['max_generation'] >= 0
        ), (
            f"{PARANOIA_VALUE_ERROR}: invalid max_generation {values['max_generation']!r}"
            + ": expected a non-negative integer, or None"
        )
        assert values['tournament_size'] >= 1, (
            f"{PARANOIA_VALUE_ERROR}: invalid tournament_size {values['tournament_size']!r}: expected at least 1"
        )
        self._values = values
