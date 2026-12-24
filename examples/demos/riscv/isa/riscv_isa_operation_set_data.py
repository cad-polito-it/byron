# This file is part of Byron v0.8 <https://pypi.org/project/byron/>
# Copyright (c) 2023-26 Giovanni Squillero and Alberto Tonda
# SPDX-License-Identifier: Apache-2.0

from __future__ import annotations

from dataclasses import dataclass
from typing import Sequence

from .riscv_operation import RiscvOperation


@dataclass
class RiscvIsaOperationSetData:
    """Data of a RISC-V operation set: name and operations."""

    set_name: str
    operations: Sequence[RiscvOperation]
