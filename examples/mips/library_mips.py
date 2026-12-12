#!/usr/bin/env python3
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
# v1 / November 2023 / Sacchet (MS)

import byron

COMMENT = '#'


def define_frame():
    register = byron.f.choice_parameter([f"${x}" for x in range(4, 27)])
    int8 = byron.f.integer_parameter(0, 2**8)

    operations_rrr = byron.f.choice_parameter(['add', 'sub', 'addu', 'subu'])
    operations_rri = byron.f.choice_parameter(['addi', 'addiu'])

    op_rrr = byron.f.macro('{op} {r1}, {r2}, {r3}', op=operations_rrr, r1=register, r2=register, r3=register)
    op_rri = byron.f.macro('{op} {r1}, {r2}, {imm}', op=operations_rri, r1=register, r2=register, imm=int8)

    conditions = byron.f.choice_parameter(['eq', 'ne', 'ge', 'lt', 'gt', 'le'])
    branch = byron.f.macro(
        'b{cond} {r1}, {r2}, {lbl}',
        cond=conditions,
        r1=register,
        r2=register,
        lbl=byron.f.local_reference(backward=True, loop=False, forward=True),
    )
    prologue_main = byron.f.macro(
        r"""# [prologue main]
.text
.global onemax
onemax:
# [end-prologue main]
"""
    )

    epilogue_main = byron.f.macro(
        r"""# [epilogue main]
jr $ra
# [end-epilogue main]
"""
    )

    prologue_sub = byron.f.macro(
        r"""# [prologue sub]
{_node}:
addiu   $sp,$sp,-8
sw      $fp,4($sp)
move    $fp,$sp
# [end-prologue sub]
""",
        _label='',  # No automatic creation of the label -- it's embedded as "{_node}:"
    )

    epilogue_sub = byron.f.macro(
        r"""# [epilogue sub]
move    $sp,$fp
lw      $fp,4($sp)
addiu   $sp,$sp,8
jr      $31
# [end-epilogue sub]
"""
    )

    core_sub = byron.framework.bunch(
        [op_rrr, op_rri, branch],
        size=(1, 5 + 1),
        weights=[operations_rrr.NUM_ALTERNATIVES, operations_rri.NUM_ALTERNATIVES, 1],
    )
    sub = byron.framework.sequence([prologue_sub, core_sub, epilogue_sub])

    jump = byron.f.macro('j {label}', label=byron.f.global_reference(sub, creative_zeal=1, first_macro=True))

    core_main = byron.framework.bunch(
        [op_rrr, op_rri, branch, jump],
        size=(10, 15 + 1),
        weights=[operations_rrr.NUM_ALTERNATIVES, operations_rri.NUM_ALTERNATIVES, 1, 1],
    )
    main = byron.framework.sequence([prologue_main, core_main, epilogue_main])

    return main
