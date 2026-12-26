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
# v1 / August 2023 / Squillero (GX)

# NOTE[GX]: Required for Python 3.13 compatibility (26-dec-2026)
from __future__ import annotations

__all__ = ["reverse_fitness"]

from functools import cache

from byron.classes.fitness import FitnessABC
from byron.global_symbols import PARANOIA_TYPE_ERROR
from byron.user_messages import check_valid_type


@cache
def reverse_fitness(fitness_class: type[FitnessABC]) -> type[FitnessABC]:
    """Reverses a fitness class, turning maximization into minimization."""
    assert check_valid_type(fitness_class, FitnessABC, subclass=True)

    class T(fitness_class):
        """The fitness class with the order reversed (minimization)."""

        __slots__ = []  # Preventing the automatic creation of __dict__

        def is_fitter(self, other: FitnessABC) -> bool:
            """Tells whether `self` is fitter than `other` (order reversed)."""
            assert self.__class__ == other.__class__, (
                f"{PARANOIA_TYPE_ERROR}: different types of fitness: '{self.__class__}' and '{other.__class__}'"
            )
            return super(T, other).is_fitter(self)

        def to_json(self) -> dict:
            """The fitness, as JSON-able data, marked as reversed."""
            return fitness_class.to_json(self) | {'reversed': True}

        def _decorate(self) -> str:
            """The fitness, as a decorated string."""
            # return 'ᴙ⟦' + fitness_class._decorate(self) + '⟧'
            return "ᴙ" + fitness_class._decorate(self)

    return T
