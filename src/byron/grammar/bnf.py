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

# NOTE[GX]: Required for Python 3.13 compatibility (26-dec-2026)
from __future__ import annotations

__all__ = ["bnf"]

from collections.abc import Callable
from typing import Any

from byron.classes.frame import FrameABC
from byron.classes.readymade_frames import SELF
from byron.classes.selement import SElement
from byron.global_symbols import PARANOIA_VALUE_ERROR
from byron.grammar.macro import MaybeMacro
from byron.tools.names import base_name
from byron.user_messages import syntax_warning_hint

from .frame import alternative, sequence
from .parameter_structural_global import _normalize_strip


def bnf(
    production: list[list[type[SElement] | MaybeMacro]],
    name: str | None = None,
    extra_parameters: dict | None = None,
    *,
    depth_limit: int | None = 20,
    strip: bool | str | Callable[[str], str] | None = True,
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
    the frame and to all its successors in the syntactic tree.

    In the phenotype, the text of the whole rule is processed as `strip` tells,
    with the same values as in ``frame_parameter``:

    - `True` (the default) or `' '`: the tokens, i.e., the texts of the macros,
      are joined with a single space, and any other run of whitespace becomes
      one too;
    - `''`: the tokens are joined with nothing;
    - `'sympy'`: the tokens are joined with a single space, and the text is
      parsed as an expression and written back by SymPy;
    - a callable `f`, from `str` to `str`: the text is `f` of the dump as it
      is, line ends included;
    - `None` or `False`: the tree is dumped as it is, by default with a token
      per line.

    Only the outermost instance is processed, not each ``SELF`` in it; under
    `'sympy'`, the `strip` of any other rule in the tree is ignored too. The
    text is then followed by the ``_text_after_macro`` of the frame, as the
    text of a macro is, except after a callable.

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
    strip : bool, str, callable, optional
        how the text of the rule is processed.
    **kwargs :
        extra parameters, whose names start with '_', e.g.,
        ``_text_after_macro=''``; any other keyword fails a paranoia check.
        The ones starting with '_text_' usually make no sense with `strip`,
        and a friendly warning says so.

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

    In byron, `num`, `var` and `term` are macros, and `expr` is the bnf frame.

    >>> var = macro('{v}', v=choice_parameter('xyz'))
    >>> num = macro('{n}', n=integer_parameter(0, 1000))
    >>> term = alternative([var, num])
    >>> op = macro('{o}', o=choice_parameter('+-*/'))
    >>> expr = bnf([[term], [op, SELF, SELF]])

    The tokens are written on one line, separated by a space. They may be
    joined with nothing, or written one per line

    >>> expr = bnf([[term], [op, SELF, SELF]], strip='')
    >>> expr = bnf([[term], [op, SELF, SELF]], strip=None)

    An expression in infix notation may be simplified by SymPy

    >>> expr = bnf([[term], ['(', SELF, op, SELF, ')']], strip='sympy')

    References
    ----------
    .. [1] https://en.wikipedia.org/wiki/Backus%E2%80%93Naur_form
    """
    assert depth_limit is None or (isinstance(depth_limit, int) and depth_limit >= 1), (
        f"{PARANOIA_VALUE_ERROR}: invalid depth limit {depth_limit!r}: expected an int >= 1 or None"
    )
    # NOTE[GX]: the rule may strip its own text, and does by default, with no
    # need of a frame parameter (26-dec-2026)
    strip_ = _normalize_strip(strip)
    spacing = [k for k in (extra_parameters or dict()) | kwargs if k.startswith('_text_')]
    assert (
        strip_ is None
        or not spacing
        or syntax_warning_hint(
            f"BNF rule{f' {name!r}' if name else ''} sets {', '.join(spacing)}, but its text is also stripped (strip={strip!r}):"
            + " expected one or the other"
            + " — use strip='' to join the tokens with nothing, or strip=None to control the spacing yourself",
        )
    )
    derivations = list()
    for expression in production:
        frame = sequence(expression)
        frame._patch_info(name='BNF:' + base_name(frame.BYRON_CLASS_NAME) + '#')
        derivations.append(frame)

    # (Any: the derivations are frames, so the alternative is a frame)
    root: Any = alternative(derivations, name=name, extra_parameters=extra_parameters, **kwargs)
    root.DEPTH_LIMIT = depth_limit
    # a static method, or a function would be bound to the frame
    root.STRIP = staticmethod(strip_) if callable(strip_) else strip_
    if not name:
        root._patch_info(name="BNF#")

    # patch derivations to include a self reference
    for derivation in root.ALTERNATIVES:
        if SELF in derivation.SEQUENCE:
            derivation.SEQUENCE = tuple(f if f != SELF else root for f in derivation.SEQUENCE)

    return root
