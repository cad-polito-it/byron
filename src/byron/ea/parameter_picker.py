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

__all__ = ['ParameterPicker']

from byron.classes.jsonable import Jsonable
from byron.classes.population import Population
from byron.global_symbols import PARANOIA_VALUE_ERROR

# the parameters, also the keys of the JSON state
_PARAMETERS = ('mu', 'lambda_', 'strength', 'tournament_size')


class ParameterPicker(Jsonable):
    """Picks the parameters of an EA, generation by generation.

    The EA asks the picker for each value when it needs it, and calls
    `update` at the end of each generation, so that a picker may adapt the
    values to the population. In this version the values are constants.

    Parameters
    ----------
    mu : int, optional
        The size of the population.
    lambda_ : int, optional
        The number of operator calls of each generation.
    strength : float, optional
        The strength of the mutations, in (0, 1].
    tournament_size : float, optional
        The number of contenders in the tournament that selects each parent;
        a fractional part is the probability of one more.
    """

    def __init__(self, *, mu: int = 10, lambda_: int = 20, strength: float = 0.8, tournament_size: float = 2) -> None:
        self._values = dict()
        self.from_json({'mu': mu, 'lambda_': lambda_, 'strength': strength, 'tournament_size': tournament_size})

    def mu(self) -> int:
        """The size of the population."""
        return self._values['mu']

    def lambda_(self) -> int:
        """The number of operator calls of the generation."""
        return self._values['lambda_']

    def strength(self) -> float:
        """The strength of the mutations."""
        return self._values['strength']

    def tournament_size(self) -> float:
        """The number of contenders in a tournament."""
        return self._values['tournament_size']

    def update(self, population: Population) -> None:
        """Adapts the values at the end of a generation: a no-op, for now."""
        pass

    def to_json(self) -> dict:
        """The values, as JSON-able data."""
        return dict(self._values)

    def from_json(self, data: dict) -> None:
        """Sets the values given, and keeps the others."""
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
        assert values['tournament_size'] >= 1, (
            f"{PARANOIA_VALUE_ERROR}: invalid tournament_size {values['tournament_size']!r}: expected at least 1"
        )
        self._values = values
