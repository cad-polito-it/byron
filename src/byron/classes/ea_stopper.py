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

__all__ = ["StopperABC"]

import abc
from typing import TYPE_CHECKING, Any

if TYPE_CHECKING:
    from byron.classes.population import Population


class StopperABC(abc.ABC):
    """Abstract base class of the stopping criteria of an evolutionary run.

    A stopper is a callable that, given the population, tells whether the
    evolution should end.
    """

    __slots__ = []  # Preventing the automatic creation of __dict__

    def __call__(self, *args: Any, **kwargs: Any) -> bool:
        return self.stop(*args, **kwargs)

    @abc.abstractmethod
    def stop(self, population: Population) -> bool:
        """Tells whether the evolution should stop."""
        raise NotImplementedError
