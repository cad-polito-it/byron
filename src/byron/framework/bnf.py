###################################|###|####################################
#   _____                          |   |                                   #
#  |  __ \--.--.----.-----.-----.  |===|  This file is part of Byron, an   #
#  |  __ <  |  |   _|  _  |     |  |___|  evolutionary source-code fuzzer. #
#  |____/ ___  |__| |_____|__|__|   ).(   Version 0.8a2 "Don Juan"         #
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
# v1.1 / December 2026 / Claude Code (CC)

__all__ = ["bnf"]

from typing import Any

from byron.classes.frame import FrameABC
from byron.classes.readymade_frames import SELF
from byron.classes.selement import SElement
from byron.framework.macro import MaybeMacro
from byron.global_symbols import PARANOIA_VALUE_ERROR
from byron.tools.names import base_name

from .framework import *


def bnf(
    production: list[list[type[SElement] | MaybeMacro]],
    name: str | None = None,
    extra_parameters: dict | None = None,
    *,
    depth_limit: int | None = 20,
    **kwargs: Any,
) -> type[FrameABC]:
    r"""Creates the class for a frame specifying a BNF derivation rule.

    The ``bnf`` specifies a single derivation rule in a Backus normal form [1]_,
    where the derivation consists of one or more alternative sequences.

    The `production` is a list of lists: the outer list contains the alternative
    sequences, and each sequence is itself a list of ``FrameABC`` or ``Macro``.
    The special frame ``SELF`` can be used to denote the symbol being defined
    and allows recursive definitions.

    The `name` identifies the frame, allowing to refer to it in other portions
    of the code.

    The `parameters` is a dictionary of parameters that are made available to
    the frame and to all its successors in the structure tree.

    Note
    ----
        The ``bnf`` is the only frame factory allowing a recursive definition.

    Parameters
    ----------
    production : list of lists
        the derivation rule.
    name : str, optional
        the name of the frame.
    extra_parameters : dict, optional
        dictionary of parameters.
    depth_limit : int, optional
        the maximum number of instances of the frame nested in each other;
        unrolling a deeper one fails with `ByronOperatorFailure`, and the
        operator is retried or aborted. `None` sets no limit, and a
        recursive rule may then overflow the Python stack.
    **kwargs :
        extra parameters, whose names start with '_', e.g.,
        ``_text_after_macro=''``; any other keyword fails a paranoia check.

    Returns
    -------
    type[FrameABC]
        The class of the frame.

    Examples
    --------
    The definition of an expression in prefix notation::

        <expr> ::= <term> | <op> <expr> <expr>
        <op>   ::= '+' | '-' | '*' | '/'
        <term> ::= <num> | <var>
        <num>  ::= 0-999
        <var>  ::= 'x' | 'y' | 'z'

    In byron, `num` and `var` are macros; `term`, a frame; and `expr`, the bnf
    frame.

    >>> var = macro('{v}', v=choice_parameter('xyz'))
    >>> num = macro('{n}', n=integer_parameter(0, 1000))
    >>> term = alternative([var, num])
    >>> op = macro('{o}', o=choice_parameter('+-*/'))
    >>> expr = bnf([[term], [op, SELF, SELF]])

    To avoid the newline after each macro when dumping the frame, one may
    specify the parameter ``_text_after_macro``

    >>> expr = bnf([[term], [op, SELF, SELF]], _text_after_macro='')


    References
    ----------
    .. [1] https://en.wikipedia.org/wiki/Backus%E2%80%93Naur_form
    """
    assert depth_limit is None or (isinstance(depth_limit, int) and depth_limit >= 1), (
        f"{PARANOIA_VALUE_ERROR}: invalid depth limit {depth_limit!r}: expected an int >= 1 or None"
    )
    derivations = list()
    for expression in production:
        frame = sequence(expression)
        frame._patch_info(name='BNF:' + base_name(frame.BYRON_CLASS_NAME) + '#')
        derivations.append(frame)

    # NOTE[CC]: fix M20, the name is given to `alternative`, which
    # checks it, instead of being set after the frame was added (18-dec-2026)
    # NOTE[CC]: the keywords go to `alternative`, which takes those starting
    # with `_` as extra parameters and rejects the others (20-dec-2026)
    root = alternative(derivations, name=name, extra_parameters=extra_parameters, **kwargs)
    root.DEPTH_LIMIT = depth_limit  # NOTE[CC]: fix H1, see _recursive_unroll (17-dec-2026)
    if not name:
        root._patch_info(name="BNF#")

    # patch derivations to include a self reference
    for derivation in root.ALTERNATIVES:
        if SELF in derivation.SEQUENCE:
            derivation.SEQUENCE = tuple(f if f != SELF else root for f in derivation.SEQUENCE)

    return root
