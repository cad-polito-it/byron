# This file is part of Byron v0.8 <https://pypi.org/project/byron/>
# Copyright (c) 2023-26 Giovanni Squillero and Alberto Tonda
# SPDX-License-Identifier: Apache-2.0

import byron
from byron.classes.frame import FrameABC


def grammar() -> type[FrameABC]:
    byron.g.set_global_parameter('_comment', '//')
    byron.g.set_global_option('$dump_node_info', False)

    # The parameter '{_byron}' can be used to get information on the current
    # system. Available fields are: 'version', 'system', 'machine', 'python',
    # and 'networkx'. To get all information use the macro 'byron.g.Info'

    int64 = byron.g.integer_parameter(0, 2**64)
    math_op = byron.g.choice_parameter(['+', '-', '*', '/', '&', '^', '|'])
    variable = byron.g.macro('var {_node} uint64', _label='')
    declarations = byron.g.bunch([variable], size=(1, 10))

    # standard
    main_prologue = byron.g.macro('package main\nfunc evolved_function() uint64 {{')
    main_prologue.baptize('prologue')
    imath = byron.g.macro(
        '{var} {op}= {num}',
        var=byron.g.global_reference(variable, creative_zeal=1),
        op=math_op,
        num=int64,
    )
    vmath = byron.g.macro(
        '{var1} = {var2} {op} {var3}',
        var1=(byron.g.global_reference(variable, creative_zeal=1)),
        op=math_op,
        var2=(byron.g.global_reference(variable)),
        var3=(byron.g.global_reference(variable)),
    )

    # proc
    subs_prologue = byron.g.macro('func {_node}(foo uint64) uint64 {{', _label='')
    subs_math = byron.g.macro('foo {op}= {num}', op=math_op, num=int64)
    subs_epilogue = byron.g.macro('return foo\n}}')
    subs = byron.g.sequence([subs_prologue, byron.g.bunch([subs_math], size=2), subs_epilogue])

    call = byron.g.macro(
        '{var1} = {sub}({var2})',
        var1=byron.g.global_reference(variable),
        sub=byron.g.global_reference(subs, creative_zeal=1, first_macro=True),
        var2=byron.g.global_reference(variable),
    )

    code = byron.g.bunch([imath, vmath, call], size=5, max_instances=1)
    main_epilogue = byron.g.macro('return {var}\n}}', var=byron.g.global_reference(variable))
    return byron.g.sequence((main_prologue, declarations, code, main_epilogue))
