# This file is part of Byron v0.8 <https://pypi.org/project/byron/>
# Copyright (c) 2023-26 Giovanni Squillero and Alberto Tonda
# SPDX-License-Identifier: Apache-2.0

from __future__ import annotations

from enum import Enum
from typing import Set

from .riscv_registers_data import RiscvRegistersData


class RiscvRegisters(RiscvRegistersData, Enum):
    """RISC-V registers, as a named enumeration."""

    ZERO = "zero"
    RETURN_ADDRESS = "ra"
    STACK_POINTER = "sp"
    GLOBAL_POINTER = "gp"
    THREAD_POINTER = "tp"
    TEMPORARIES = ("t", 7)
    SAVED = ("s", 12)
    ARGUMENTS = ("a", 8)

    def __init__(self, type: str, count: int = 1) -> None:
        self._type = type
        self._count = count

    @property
    def register_set(self) -> Set[str]:
        """Returns the names of the registers of this set."""
        if self._count == 1:
            return {self._type}
        else:
            return set(f"{self._type}{n}" for n in range(self._count))
