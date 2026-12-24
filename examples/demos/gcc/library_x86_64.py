# This file is part of Byron v0.8 <https://pypi.org/project/byron/>
# Copyright (c) 2023-26 Giovanni Squillero and Alberto Tonda
# SPDX-License-Identifier: Apache-2.0

# NOTE: https://www.scivision.dev/windows-symbolic-link-permission-enable/

import byron

COMMENT = '#'


def define_frame() -> type[byron.classes.FrameABC]:
    """Defines the grammar of the x86-64 assembly programs."""
    prologue = byron.f.macro(
        """
    .text
    .globl	onemax
onemax:
    pushq	%rbp
    movq	%rsp, %rbp
        """
    )

    epilogue = byron.f.macro(
        """
	popq	%rbp
	ret
        """
    )

    op = byron.f.macro("	movl	${val:#x}, %eax", val=byron.f.integer_parameter(0, 2**32))

    core = byron.framework.bunch(op, size=(10, 50 + 1))
    return byron.framework.sequence([prologue, core, epilogue])
