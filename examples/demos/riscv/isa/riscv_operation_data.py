# This file is part of Byron v0.8 <https://pypi.org/project/byron/>
# Copyright (c) 2023-26 Giovanni Squillero and Alberto Tonda
# SPDX-License-Identifier: Apache-2.0

from __future__ import annotations

from dataclasses import dataclass

from .riscv_instruction_format import RiscvInstructionFormat


@dataclass
class RiscvOperationData:
    """Data of a RISC-V operation: mnemonic and format."""

    op_name: str
    op_format: RiscvInstructionFormat
