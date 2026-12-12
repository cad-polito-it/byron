###################################|###|####################################
#   _____                          |   |                                   #
#  |  __ \--.--.----.-----.-----.  |===|  This file is part of Byron, an   #
#  |  __ <  |  |   _|  _  |     |  |___|  evolutionary source-code fuzzer. #
#  |____/ ___  |__| |_____|__|__|   ).(   Version 0.8a1 "Don Juan"         #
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
# v1 / March 2024 / Masetta (DM)

from __future__ import annotations

from enum import Enum
from typing import Set

from .riscv_registers_data import RiscvRegistersData


class RiscvRegisters(RiscvRegistersData, Enum):
    ZERO = "zero"
    RETURN_ADDRESS = "ra"
    STACK_POINTER = "sp"
    GLOBAL_POINTER = "gp"
    THREAD_POINTER = "tp"
    TEMPORARIES = ("t", 7)
    SAVED = ("s", 12)
    ARGUMENTS = ("a", 8)

    def __init__(self, type: str, count=1):
        self._type = type
        self._count = count

    @property
    def register_set(self) -> Set[str]:
        if self._count == 1:
            return {self._type}
        else:
            return set(f"{self._type}{n}" for n in range(self._count))
