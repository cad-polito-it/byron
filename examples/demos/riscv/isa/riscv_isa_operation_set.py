# This file is part of Byron v0.8 <https://pypi.org/project/byron/>
# Copyright (c) 2023-26 Giovanni Squillero and Alberto Tonda
# SPDX-License-Identifier: Apache-2.0

from __future__ import annotations

from enum import Enum
from typing import List

from .riscv_isa_operation_set_data import RiscvIsaOperationSetData, RiscvOperation


class RiscvIsaOperationSet(RiscvIsaOperationSetData, Enum):
    """A named set of RISC-V operations."""

    def __init__(self, set_name: str, operations: List[RiscvOperation]) -> None:
        self._set_name = set_name
        self._operations = operations

    @property
    def set_name(self) -> str:
        """Returns the name of the operation set."""
        return self._set_name

    @property
    def operations(self) -> List[RiscvOperation]:
        """Returns the operations of the set."""
        return self._operations
