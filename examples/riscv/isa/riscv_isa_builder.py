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
# v1 / December 2023 / Masetta (DM)

from __future__ import annotations

from typing import Dict, Set

from .riscv_instruction_format import RiscvInstructionFormat
from .riscv_isa import RiscvIsa
from .riscv_isa_base import RiscvIsaBase
from .riscv_isa_extension import RiscvIsaExtension
from .riscv_isa_operation_set import RiscvIsaOperationSet
from .riscv_operation import RiscvOperation
from .riscv_registers import RiscvRegisters


class RiscvIsaBuilder:
    def __init__(self):
        self._operations: Dict[RiscvInstructionFormat, Set[str]] = dict()
        self._registers: Set[str] = set()

    def set_base_isa(self, base_isa: RiscvIsaBase) -> RiscvIsaBuilder:
        for op in base_isa.operations:
            _ = self.add_operation(op)
        return self

    def add_extension(self, extension: RiscvIsaExtension) -> RiscvIsaBuilder:
        for op in extension.operations:
            _ = self.add_operation(op)
        return self

    def add_operation_set(self, op_set: RiscvIsaOperationSet) -> RiscvIsaBuilder:
        for op in op_set.operations:
            _ = self.add_operation(op)
        return self

    def add_operation(self, operation: RiscvOperation) -> RiscvIsaBuilder:
        if operation.op_format not in self._operations:
            self._operations[operation.op_format] = set()
        self._operations[operation.op_format].add(operation.op_name)
        return self

    def add_register_set(self, registers: RiscvRegisters) -> RiscvIsaBuilder:
        self._registers.update(registers.register_set)
        return self

    def build(self) -> RiscvIsa:
        return RiscvIsa(self._operations, self._registers)
