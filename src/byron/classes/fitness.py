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
# v1.1 / December 2026 / Claude Code (CC)

# NOTE[GX]: Required for Python 3.13 compatibility (26-dec-2026)
from __future__ import annotations

__all__ = ["FitnessABC"]

from abc import ABC, abstractmethod
from typing import Any

# from byron.classes.paranoid import Paranoid
import byron.global_symbols  # noqa: F401
import byron.user_messages  # noqa: F401
from byron.global_symbols import PARANOIA_TYPE_ERROR


# class FitnessABC(Paranoid, ABC):
class FitnessABC(ABC):
    """Fitness of a phenotype, handles multiple formats (e.g., scalar, tuple).

    The class also redefines the relational operator in order to handle
    different types of optimization (e.g., maximization, minimization) and to
    provide limited support to more complex scenarios (e.g., multi-objective
    optimization)

    Equalities ('==' and '!=') are based on `is_distinguishable`.

    Single angular-bracket operators ('>', '<', '>=', and '<=') are based on
    `is_fitter` and may be randomized (i.e., the result may not be
    reproducible).

    Double angular-bracket operators ('>>' and '<<') are based on `is_dominant`
    and the result is stable. By default, `is_dominant` is defined as
    `is_fitter`.

    When subclassing, one should only redefine `is_fitter`, and optionally
    `is_distinguishable` and `is_dominant`; `is_dominant` **must** be changed if
    `is_fitter` is randomized, making the result not reproducible.

    Additional sanity checks should be added to `check_comparable`. Subclasses
    may redefine the `decorate` method to change the value appearance.
    """

    __slots__ = []  # Preventing the automatic creation of __dict__

    @abstractmethod
    def is_fitter(self, other: FitnessABC) -> bool:
        """Checks whether fitter than the other (result may be accidental)."""
        assert self.check_comparable(other)
        return super().__gt__(other)

    def is_dominant(self, other: FitnessABC) -> bool:
        """Checks whether dominates the other (result is certain)."""
        return self.is_fitter(other)

    def is_distinguishable(self, other: FitnessABC) -> bool:
        """Checks whether differences from the other fitness are perceivable."""
        assert self.check_comparable(other)
        return super().__ne__(other)

    def check_comparable(self, other: FitnessABC) -> bool:
        """Checks that `other` is a fitness of the same type as `self`."""
        assert self.__class__ == other.__class__, (
            f"{PARANOIA_TYPE_ERROR}: Different Fitness types: {self.__class__} and {other.__class__}."
        )
        return True

    def _decorate(self) -> str:
        """Represent the individual fitness value with a nice string."""
        return f"{super().__str__()}"

    # FINAL/WARNINGS

    # (Any: as in object.__eq__; mixins such as float define other types)
    def __eq__(self, other: Any) -> bool:
        return not self.is_distinguishable(other)

    def __ne__(self, other: Any) -> bool:
        return self.is_distinguishable(other)

    def __gt__(self, other: Any) -> bool:
        return self.is_fitter(other)

    def __lt__(self, other: Any) -> bool:
        return other.is_fitter(self)

    def __ge__(self, other: Any) -> bool:
        return not self.__lt__(other)

    def __le__(self, other: Any) -> bool:
        return not self.__gt__(other)

    def __rshift__(self, other: Any) -> bool:
        return self.is_dominant(other)

    def __lshift__(self, other: Any) -> bool:
        return other.is_dominant(self)

    def __str__(self) -> str:
        # Double parentheses: ⸨ ⸩  (U+2E28, U+2E29)
        # White parentheses: ⦅ ⦆  (U+2985, U+2986)
        # Fullwidth white parentheses:｟ ｠ (U+FF5F, U+FF60)
        # Math white square parentheses: ⟦ ⟧ (U+27E6, U+27E7)
        # Z notation binding bracket: ⦉ ⦊
        # Curved angled bracket: ⧼ ⧽
        return self._decorate() + "Ƒ"

    def __repr__(self) -> str:
        return f"<{self.__class__.__module__}.{self.__class__.__name__} @ {hex(id(self))}>"

    def __hash__(self) -> int:
        return super().__hash__()

    def run_paranoia_checks(self) -> bool:
        """Checks the consistency of the fitness: there is nothing to check.

        Subclasses may add their own checks. It always returns `True`, so it
        can be used as `assert fitness.run_paranoia_checks()`.
        """
        return True
