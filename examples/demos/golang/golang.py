# This file is part of Byron v0.8 <https://pypi.org/project/byron/>
# Copyright (c) 2023-26 Giovanni Squillero and Alberto Tonda
# SPDX-License-Identifier: Apache-2.0

import byron


def framework() -> type:
    """Returns the grammar of a Go program whose function returns a uint64.

    The program declares a few local variables, then defines
    `evolved_function`, a sequence of arithmetic and logic operations on
    them and calls to the helper functions, which are defined in the same
    way and work on their argument `foo`.

    Returns
    -------
    type
        The top frame of the grammar.
    """

    byron.f.set_global_parameter('_comment', '//')
    byron.f.set_global_option('$dump_node_info', False)

    # data types
    small_int = byron.f.integer_parameter(0, 2**8)
    variable = byron.f.macro('var {_node} uint64 = {val}', val=small_int, _label='')

    # operators
    math_op = byron.f.choice_parameter(['+', '-', '*', '/', '%', '&', '|', '^', '>>', '<<'])
    # scope=1: the frame around the bunch, i.e., the function it is in
    imath = byron.f.macro(
        '{var} {op}= {num}',
        var=byron.f.global_reference(variable, scope=1),
        op=math_op,
        num=small_int,
    )
    dmath = byron.f.macro(
        '{var1} {op}= {var2}',
        var1=byron.f.global_reference(variable, scope=1),
        op=math_op,
        var2=byron.f.global_reference(variable, scope=1),
    )

    # subroutines; scope=0: the subroutine itself, the frame the macro is in
    subroutine = byron.f.sequence(
        [
            byron.f.macro('func {_node}(foo uint64) uint64 {{', _label=''),
            byron.f.bunch([variable], size=(0, 10, 0)),
            byron.f.macro('{var} = foo', var=byron.f.global_reference(variable, scope=0)),
            byron.f.bunch([imath, dmath], size=(1, 10)),
            byron.f.macro('return {var}\n}}', var=byron.f.global_reference(variable, scope=0)),
        ],
    )
    call = byron.f.macro(
        '{var} = {sub}({val})',
        var=byron.f.global_reference(variable, scope=1),
        val=small_int,
        sub=byron.f.global_reference(subroutine),
    )

    # the program
    return byron.f.sequence(
        [
            'package main',
            'func evolved_function() uint64 {',
            byron.f.bunch([variable], size=(0, 10, 0)),
            byron.f.bunch([call, imath], weights=[1, 5], size=(1, 100)),
            byron.f.macro('return {var}', var=byron.f.global_reference(variable, scope=0)),
            '}',
        ]
    )
