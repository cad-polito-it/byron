# This file is part of Byron v0.8 <https://pypi.org/project/byron/>
# Copyright (c) 2023-26 Giovanni Squillero and Alberto Tonda
# SPDX-License-Identifier: Apache-2.0

"""A richer grammar of a Go program whose function returns a uint64.

Like `golang.py`, but the code also contains `if` (with an optional `else`),
`while` loops (`for` with a condition) and `switch` statements, and the
helper functions take zero, one or two parameters. The only data type is the
scalar `uint64`. The file name is not a valid module name: load it with
`importlib`, or copy `framework()` into a module.
"""

import byron

# the parameters of the helper functions, by number
PARAMETERS = ((), ('a',), ('a', 'b'))
# a loop runs at most this many times: an endless loop would only waste the
# second the evaluation is given
MAX_ITERATIONS = 64


def _assignments(variable: type, parameters: tuple[str, ...]) -> list[type]:
    """Returns the simple statements of a function body.

    The statements work on the package-level variables and, inside a helper
    function, on its `parameters` too.
    """

    # constants are never 0: '/= 0' and '%= 0' do not compile
    small_int = byron.f.integer_parameter(1, 256)
    const_op = byron.f.choice_parameter(['+', '-', '*', '/', '%', '&', '|', '^', '>>', '<<'])
    # between variables, '/' and '%' could divide by 0: 'div' in main.go
    # returns 0 instead
    var_op = byron.f.choice_parameter(['+', '-', '*', '&', '|', '^', '>>', '<<'])
    statements = [
        byron.f.macro(
            '{var} {op}= {num}',
            var=byron.f.global_reference(variable, creative_zeal=1),
            op=const_op,
            num=small_int,
        ),
        byron.f.macro(
            '{var1} = {var2} {op} {var3}',
            var1=byron.f.global_reference(variable, creative_zeal=1),
            op=var_op,
            var2=byron.f.global_reference(variable),
            var3=byron.f.global_reference(variable),
        ),
        byron.f.macro(
            '{var1} = div({var2}, {var3})',
            var1=byron.f.global_reference(variable, creative_zeal=1),
            var2=byron.f.global_reference(variable),
            var3=byron.f.global_reference(variable),
        ),
    ]
    if parameters:
        # parameters are local variables: they can be read and assigned
        parameter = byron.f.choice_parameter(parameters)
        statements += [
            byron.f.macro('{par} {op}= {num}', par=parameter, op=const_op, num=small_int),
            byron.f.macro(
                '{var} = {par} {op} {var}',
                var=byron.f.global_reference(variable),
                op=var_op,
                par=parameter,
            ),
            byron.f.macro(
                '{par} = {var} {op} {par}',
                var=byron.f.global_reference(variable),
                op=var_op,
                par=parameter,
            ),
        ]
    return statements


def _condition(variable: type, text: str) -> type:
    """Returns the alternative forms of a line that holds a condition.

    In `text`, `{cond}` is replaced by the comparison of two variables or of
    a variable and a constant.
    """

    compare_op = byron.f.choice_parameter(['==', '!=', '<', '<=', '>', '>='])
    return byron.f.alternative(
        [
            byron.f.macro(
                text.replace('{cond}', '{var1} {op} {var2}'),
                var1=byron.f.global_reference(variable),
                op=compare_op,
                var2=byron.f.global_reference(variable),
            ),
            byron.f.macro(
                text.replace('{cond}', '{var} {op} {num}'),
                var=byron.f.global_reference(variable),
                op=compare_op,
                num=byron.f.integer_parameter(0, 256),
            ),
        ]
    )


def _body(variable: type, parameters: tuple[str, ...], calls: list[type], size: tuple[int, int]) -> type:
    """Returns the bunch of statements of a function body.

    The body holds simple statements, the `calls` and the compound
    statements `if`, `while` and `switch`. These hold only simple statements
    and calls, as a frame cannot contain itself.
    """

    simple = _assignments(variable, parameters) + calls

    def block(min_size: int) -> type:
        """Returns a block of simple statements inside a compound one."""
        return byron.f.bunch(simple, size=(min_size, 5), _text_before_macro='\t\t')

    if_statement = byron.f.sequence(
        [
            _condition(variable, 'if {cond} {{'),
            block(1),
            byron.f.alternative(['}', byron.f.sequence(['} else {', block(1), '}'])]),
        ]
    )
    # Go has no 'while': a 'for' with a condition is the same; the counter
    # 'n' stops the loop if the condition does not
    while_statement = byron.f.sequence(
        [
            _condition(variable, 'for n := 0; {cond} && n < ' + str(MAX_ITERATIONS) + '; n++ {{'),
            block(1),
            '}',
        ]
    )
    # case labels must be distinct constants; a case may be empty, as Go
    # does not fall through
    switch_statement = byron.f.sequence(
        [
            byron.f.macro('switch {var} % 3 {{', var=byron.f.global_reference(variable)),
            'case 0:',
            block(0),
            'case 1:',
            block(0),
            'default:',
            block(0),
            '}',
        ]
    )
    weights = [4] * len(simple) + [1, 1, 1]
    return byron.f.bunch(
        simple + [if_statement, while_statement, switch_statement],
        weights=weights,
        size=size,
        _text_before_macro='\t',
    )


def framework() -> type:
    """Returns the richer grammar of a Go program returning a uint64.

    The program declares a few package-level variables, then defines
    `evolved_function`, a sequence of statements on them: assignments,
    `if`, `while`, `switch`, and calls to the helper functions it needs.
    A helper function takes zero, one or two `uint64` parameters, works on
    them and on the variables in the same way, and returns a `uint64`; it
    does not call other helper functions, so a recursion cannot occur.
    Package-level variables may be left unused, while Go rejects unused local
    ones.

    Returns
    -------
    type
        The top frame of the grammar.
    """

    byron.f.set_global_parameter('_comment', '//')
    byron.f.set_global_option('$dump_node_info', False)

    variable = byron.f.macro('var {_node} uint64 = {val}', val=byron.f.integer_parameter(0, 256), _label='')
    # the global references create the new variables in this bunch, which
    # must have room for them; it is defined first, as they look for it
    variables = byron.f.bunch([variable], size=(2, 20))

    # helper functions: 'func nNN(a, b uint64) uint64 { ... return ... }'
    functions = list()
    for parameters in PARAMETERS:
        signature = ', '.join(parameters) + ' uint64' if parameters else ''
        if parameters:
            epilogue = byron.f.macro(
                '\treturn {par} {op} {var}\n}}',
                par=byron.f.choice_parameter(parameters),
                op=byron.f.choice_parameter(['+', '-', '*', '&', '|', '^']),
                var=byron.f.global_reference(variable),
            )
        else:
            epilogue = byron.f.macro('\treturn {var}\n}}', var=byron.f.global_reference(variable))
        functions.append(
            byron.f.sequence(
                [
                    byron.f.macro('func {_node}(' + signature + ') uint64 {{', _label=''),
                    _body(variable, parameters, [], size=(1, 10)),
                    epilogue,
                ],
                name=f'function{len(parameters)}',
            )
        )

    # calls to the helper functions, existing ones or new ones
    calls = [
        byron.f.macro(
            '{var} = {sub}(' + ', '.join('{' + p + '}' for p in parameters) + ')',
            var=byron.f.global_reference(variable, creative_zeal=1),
            sub=byron.f.global_reference(function, creative_zeal=1, first_macro=True),
            **{p: byron.f.global_reference(variable) for p in parameters},
        )
        for parameters, function in zip(PARAMETERS, functions)
    ]

    return byron.f.sequence(
        [
            'package main',
            variables,
            'func evolved_function() uint64 {',
            _body(variable, (), calls, size=(2, 20)),
            byron.f.macro('\treturn {var}\n}}', var=byron.f.global_reference(variable)),
        ],
        max_instances=1,
    )
