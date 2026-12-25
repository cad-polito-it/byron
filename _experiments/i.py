# This file is part of Byron v0.8 <https://pypi.org/project/byron/>
# Copyright (c) 2023-26 Giovanni Squillero and Alberto Tonda
# SPDX-License-Identifier: Apache-2.0

import byron

asm_instruction = byron.g.macro(
    "{inst} {reg}, 0x{imm:04x}",
    inst=byron.g.choice_parameter(["add", "sub", "and", "or", "xor"]),
    reg=byron.g.choice_parameter(["ax", "bx", "cx", "dx"]),
    imm=byron.g.integer_parameter(0, 2**16),
)

section_proc = byron.g.sequence(
    [byron.g.macro("proc {_node} near:"), byron.g.bunch(asm_instruction, 3), byron.g.macro("ret")], name="zap"
)

asm_call = byron.g.macro("call {target}", target=byron.g.global_reference("zap", creative_zeal=1))

byron.g.as_forest(asm_call)
