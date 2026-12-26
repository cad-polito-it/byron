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

__all__ = ["MaybeMacro", "as_macro", "macro"]

from functools import lru_cache
from typing import Any

from byron.classes.macro import Macro
from byron.classes.node_view import NodeView
from byron.classes.parameter import ParameterABC
from byron.global_symbols import PARANOIA_VALUE_ERROR
from byron.grammar.parameter import as_parameter

# from byron.user_messages import *
from byron.user_messages import check_valid_type, check_valid_types

# NOTE[GX]: what a factory accepts where it needs a macro: a macro class, or
# a string that `as_macro` turns into a fixed macro (20-dec-2026)
type MaybeMacro = type[Macro] | str


# NOTE[GX]: fix, @cache gave the class of _w=1 for _w=1.0: `types` is in the
# key, as `typed` does not look inside the tuples (17-dec-2026)
@lru_cache(maxsize=None, typed=True)
def _macro(
    text: str,
    macro_parameters: tuple[tuple[str, type[ParameterABC]]],
    extra_parameters: tuple[tuple[str, Any]],
    types: tuple[type, ...],
    safe_format: bool = False,
    *,
    auto: bool = False,
) -> type[Macro]:
    """Returns a macro class with the given text and parameters."""

    class M(Macro):
        """The macro class built by `_macro`."""

        TEXT = text
        PARAMETERS = dict(macro_parameters)
        EXTRA_PARAMETERS = dict(extra_parameters) if extra_parameters else dict()
        SAFE_FORMAT = safe_format

        __slots__ = []  # Preventing the automatic creation of __dict__

    # NOTE[GX]: `auto` is part of the cache key, so a string cast by
    # `as_macro` gets a class of its own, named once, here (20-dec-2026)
    if auto:
        M._patch_info(name='Auto#')
    elif not macro_parameters:
        M._patch_info(name='Fixed#')
    else:
        M._patch_info(name='User#')

    M.add_node_check(_check_parameters)

    return M


def macro(text: str, *, safe_format: bool = False, **parameters: Any) -> type[Macro]:
    """Class factory: Returns the class for a specific macro.

    A macro is a fragment of text with variable elements, the `parameters`,
    appearing in curly brackets, e.g.,
    ``"My name is {surname}, {name} {surname}"``.

    Parameters are specified as keyword arguments. A string is a parameter
    with a fixed value (see `as_parameter`), and ``P1 | P2`` a parameter that
    is either `P1` or `P2` (see `alternative`).

    Note: The text and the parameters are eventually parsed by the
    ``str.format()``, thus the `Format Specification Mini-Language` `[1]`_ may
    be used.

    Parameters
    ----------
    text :
        the text of the macro in f-string format.
    safe_format :
        if True, use safe substitution that ignores unknown {placeholders} in
        the text. This is useful when the macro text contains literal braces
        (e.g., JSON content). The placeholders of the parameters may have a
        conversion and a format specification (``{v:#x}``), but those with an
        attribute (``{_node.type_}``) or a nested specification (``{v:{w}}``)
        are not filled, nor are those with a specification not valid for the
        value. Default is False (standard str.format() behavior).
    parameters :
        parameters used in the macro.

    Returns
    -------
    A macro. Equal arguments give the same class, unless an extra parameter is
    unhashable, e.g., a list: then every call gives a new class.

    Examples
    --------
    Macro that displays the same 8-bit integer in decimal and hexadecimal
    formats

    >>> M = macro(
    ...     'Decimal {v} is {v:#x} in hexadecimal', v=integer_parameter(0, 256)
    ... )
    >>> m = M()

    Macro with JSON content using safe_format to avoid KeyError on literal
    braces

    >>> M = macro(
    ...     '{"kind": "LITERAL", "value": {val}}',
    ...     safe_format=True,
    ...     val=integer_parameter(0, 100),
    ... )

    References
    ----------
    .. [1] https://docs.python.org/3/library/string.html#formatspec
    """
    assert check_valid_type(text, str)
    macro_parameters = list()
    extra_parameters = list()
    for n, p in parameters.items():
        if n[0] != "_":
            assert Macro.is_name_valid(n), f"{PARANOIA_VALUE_ERROR}: invalid parameter name: {n!r}"
            # NOTE[GX]: a string is a fixed parameter (25-dec-2026)
            macro_parameters.append((n, as_parameter(p)))
        else:
            extra_parameters.append((n, p))

    extra_parameters = tuple(sorted(extra_parameters))
    types = tuple(type(v) for _, v in extra_parameters)
    # NOTE[GX]: fix L22, the cache raised `TypeError` on an unhashable extra
    # parameter, which frames accept: such a macro is not cached (26-dec-2026)
    factory = _macro
    try:
        hash(extra_parameters)
    except TypeError:
        factory = _macro.__wrapped__
    return factory(text, tuple(sorted(macro_parameters)), extra_parameters, types, safe_format)


def as_macro(element: MaybeMacro) -> type[Macro]:
    """Casts a string to a fixed macro; returns a macro class as it is.

    A string becomes a macro without parameters, with the string as its text,
    named `Auto#n`; like any macro, it can be the target of a global
    reference. Braces are literal, e.g., ``'func main() {'``: only a
    placeholder ``{name}`` that names an extra parameter or an option, such
    as ``{_node}``, is replaced, and ``'{{'`` stays as it is. Equal strings
    give the same class.

    Parameters
    ----------
    element : MaybeMacro
        A macro class or a string.

    Returns
    -------
    type[Macro]
        The macro class.
    """
    if isinstance(element, str):
        # NOTE[GX]: safe format, braces in a cast string need no doubling
        # (20-dec-2026)
        return _macro(element, (), (), (), True, auto=True)
    assert check_valid_types(element, Macro, subclass=True)
    return element


def _check_parameters(node_view: NodeView) -> bool:
    """Checks that all the parameters of the node hold a correct value."""
    # skip type and _selement because you don't need to check them
    return all(
        node_view.node_attributes[p].is_correct(node_view.node_attributes[p].value)
        for p in node_view.node_attributes
        if p[0] != '_' and p[0] != '%'
    )
