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
# v1 / August 2023 / Squillero (GX)
# v2 / December 2026 / Claude Code (CC)
# v3 / December 2026 / Claude Code (CC)

import byron


def framework() -> type:
    """Returns the grammar of a Go program whose function returns a uint64.

    The program declares a few package-level variables, then defines
    `evolved_function`, a sequence of arithmetic and logic operations on
    them, plus the helper functions it calls. A helper function works on its
    argument `foo`, and can call helper functions, itself included.
    Package-level variables may be left unused, while Go rejects unused local
    ones.

    Returns
    -------
    type
        The top frame of the grammar.
    """

    byron.f.set_global_parameter('_comment', '//')
    byron.f.set_global_option('$dump_node_info', False)

    # The parameter '{_byron}' can be used to get information on the current
    # system. Available fields are: 'version', 'system', 'machine', 'python',
    # and 'networkx'. To get all information use the macro 'byron.f.Info'

    # Small constants, never 0: '/= 0' does not compile, and 64 ones cannot
    # come from a single constant. There is no '-', as '0 - 1' gives 64 ones
    small_int = byron.f.integer_parameter(1, 256)
    math_op = byron.f.choice_parameter(['+', '*', '/', '&', '^', '|'])
    # between variables, '/' could divide by 0: see 'div' in main.go
    var_op = byron.f.choice_parameter(['+', '*', '&', '^', '|'])
    variable = byron.f.macro('var {_node} uint64', _label='')

    # standard
    header = byron.f.macro('package main')
    main_prologue = byron.f.macro('func evolved_function() uint64 {{')
    imath = byron.f.macro(
        '{var} {op}= {num}',
        var=byron.f.global_reference(variable, creative_zeal=1),
        op=math_op,
        num=small_int,
    )
    vmath = byron.f.macro(
        '{var1} = {var2} {op} {var3}',
        var1=byron.f.global_reference(variable, creative_zeal=1),
        op=var_op,
        var2=byron.f.global_reference(variable),
        var3=byron.f.global_reference(variable),
    )
    vdiv = byron.f.macro(
        '{var1} = div({var2}, {var3})',
        var1=byron.f.global_reference(variable, creative_zeal=1),
        var2=byron.f.global_reference(variable),
        var3=byron.f.global_reference(variable),
    )
    # NOTE[GX]: in macro definition "name='prologue'"" would be considered an
    # (illegal) parameter
    main_epilogue = byron.f.macro('\treturn {var}\n}}', var=byron.f.global_reference(variable))
    main_prologue.baptize('prologue')
    main_epilogue.baptize('epilogue')

    # NOTE[CC]: helper functions call helper functions (16-dec-2026)
    # helper functions: 'func nNN(foo uint64) uint64 { ... return foo }'
    subs_prologue = byron.f.macro('func {_node}(foo uint64) uint64 {{', _label='')
    subs_math = byron.f.macro('foo {op}= {num}', op=math_op, num=small_int)
    # a helper function may call any helper function, itself included, or a
    # new one; the target is named, as 'function' is not defined yet. A
    # recursion never ends: the program overflows its stack
    subs_call = byron.f.macro(
        'foo = {sub}(foo)', sub=byron.f.global_reference('function', creative_zeal=1, first_macro=True)
    )
    subs_epilogue = byron.f.macro('\treturn foo\n}}')
    subs_body = byron.f.bunch(
        [subs_math, subs_call], weights=(6, 1), size=(2, 10), extra_parameters={'_text_before_macro': '\t'}
    )
    subs = byron.f.sequence([subs_prologue, subs_body, subs_epilogue], name='function')

    call = byron.f.macro(
        '{var1} = {sub}({var2})',
        var1=byron.f.global_reference(variable),
        sub=byron.f.global_reference(subs, creative_zeal=1, first_macro=True),
        var2=byron.f.global_reference(variable),
    )

    few_default_vars = byron.f.bunch([variable], size=2)
    # NOTE[GX]: Force all newly created variables to appear after the few
    # default ones
    variable.force_parent(few_default_vars)
    code = byron.f.bunch(
        [imath, vmath, vdiv, call],
        weights=(3, 3, 1, 1),
        size=(2, 20),
        name='body',
        extra_parameters={'_text_before_macro': '\t'},
    )
    return byron.f.sequence((header, few_default_vars, main_prologue, code, main_epilogue), max_instances=1)
