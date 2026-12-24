# This file is part of Byron v0.8 <https://pypi.org/project/byron/>
# Copyright (c) 2023-26 Giovanni Squillero and Alberto Tonda
# SPDX-License-Identifier: Apache-2.0

from __future__ import annotations

from dataclasses import dataclass, field


@dataclass
class RiscvRegistersData:
    """Data of a set of RISC-V registers: type and count."""

    type: str
    count: int = field(default=1)
