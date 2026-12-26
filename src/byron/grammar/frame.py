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

__all__ = ["FrameLike", "alternative", "as_frame", "bunch", "sequence"]

from collections import abc
from collections.abc import Sequence
from functools import partial
from typing import Any

from byron.classes.frame import FrameABC, FrameAlternative, FrameBunch, FrameSequence, MacroBunch
from byron.classes.macro import Macro, MacroAlternative
from byron.classes.node_reference import NodeReference
from byron.classes.parameter import ParameterABC
from byron.classes.readymade_frames import SELF
from byron.classes.readymade_macros import MacroZero
from byron.classes.selement import SElement
from byron.global_symbols import PARANOIA_TYPE_ERROR, PARANOIA_VALUE_ERROR, SE_DIRECTORY
from byron.grammar.macro import MaybeMacro, as_macro, macro
from byron.grammar.parameter import _parameter_alternative, as_parameter
from byron.grammar.utilities import cook_extra_parameters, cook_selement_list
from byron.randy import rrandom
from byron.tools.selector import select_nodes
from byron.user_messages import ByronError, check_valid_length, check_valid_type, check_valid_types, syntax_warning_hint

# NOTE[GX]: a math-like notation: `A | B` is an alternative, `A + B` a
# sequence, and `[A | B]`, a list of one element, a nested group; the casts of
# lists, tuples and sets, and `A - B`, were removed (25-dec-2026)
type FrameLike = type[SElement] | str | list
"""An element of the grammar, or something cast to one: a string is a
fixed macro, a list of one element the element itself, as a nested group."""

# The classes that may appear in annotations, as in `SElement | None`: they
# are not elements of a grammar, and `|` keeps building a union type
_ABSTRACT_ELEMENTS = (SElement, Macro, MacroAlternative, FrameABC, MacroZero, SELF)

# The sequences of one macro made by `as_frame`, one per macro
_UPSCALED_MACROS: dict[type[Macro], type[FrameABC]] = dict()


def _is_operand(element: object) -> bool:
    """Tells whether an element can be an operand of `|` and `+`.

    The base classes of the parameters, such as `ParameterABC`, are not
    elements of a grammar: like `_ABSTRACT_ELEMENTS`, they are used in
    annotations.
    """
    if isinstance(element, (str, list)):
        return True
    if not isinstance(element, type):
        return False
    if issubclass(element, ParameterABC):
        return element.__module__ != ParameterABC.__module__
    return issubclass(element, (Macro, FrameABC)) and not any(element is a for a in _ABSTRACT_ELEMENTS)


def _sort_key(element: object) -> tuple:
    """Gives a key that orders the elements of a set the same in every run.

    Sets iterate in hash order, and the hash of a string changes from run to
    run (`PYTHONHASHSEED`): strings are ordered by their text, and classes by
    their ids, which are the same from run to run.
    """
    if isinstance(element, str):
        return 0, element
    if isinstance(element, type) and issubclass(element, SElement):
        return 1, element.BYRON_CLASS_ID
    return 2, repr(element)


def _sorted_set(elements: abc.Collection) -> list:
    """Lists the elements of a set in an order that does not change."""
    if isinstance(elements, (set, frozenset)):
        return sorted(elements, key=_sort_key)
    return list(elements)


def _ungroup(element: Any) -> Any:
    """Takes the element out of a group in square brackets, e.g., `[A | B]`.

    A group is a list of exactly one element. A list of more elements, a
    tuple and a set fail a paranoia check, as they have no meaning inside a
    frame; anything else is returned as it is, and checked by the factory.
    """
    if isinstance(element, list):
        assert len(element) == 1, (
            f"{PARANOIA_VALUE_ERROR}: list of {len(element)} elements {element!r} inside the grammar:"
            + " expected one element, a nested group such as [A | B]"
            + " — write a sequence as 'A + B' and an alternative as 'A | B'"
        )
        (element,) = element
        return _ungroup(element)
    assert not isinstance(element, (tuple, set, frozenset)), (
        f"{PARANOIA_TYPE_ERROR}: invalid {type(element).__name__} {element!r} inside the grammar:"
        + " expected an element of the grammar or a string"
        + " — write a sequence as 'A + B' and an alternative as 'A | B'"
    )
    return element


def as_frame(element: FrameLike) -> type[FrameABC]:
    """Casts an element of the grammar to a frame.

    A frame is returned as it is. A macro, or a string, which is cast to a
    fixed macro by `as_macro`, becomes a sequence of one macro: the same
    macro always gives the same sequence. A parameter is first written in a
    macro of its own. A list of one element is the element itself.

    Parameters
    ----------
    element : FrameLike
        A frame, a macro, a parameter, a string, or a list of one of them.

    Returns
    -------
    type[FrameABC]
        The frame class.

    Examples
    --------
    >>> as_frame('nop')  # a sequence of the fixed macro 'nop'
    """
    element = _ungroup(element)
    if isinstance(element, type) and issubclass(element, ParameterABC):
        element = macro('{p}', p=element)
    if isinstance(element, str) or issubclass(element, Macro):
        macro_ = as_macro(element)
        if macro_ not in _UPSCALED_MACROS:
            _UPSCALED_MACROS[macro_] = sequence([macro_])
        return _UPSCALED_MACROS[macro_]
    assert check_valid_types(element, FrameABC, subclass=True)
    return element


def _operands(operator: str, element: Any) -> list:
    """Lists the elements an operand brings to the result of `operator`.

    An operand built by the same operator, that has kept its automatic name,
    is spliced, so that `A | B | C` is one alternative of three and
    `A + B + C` one sequence of three. A group in square brackets is not:
    `[A | B] | C` is an alternative of two.
    """
    if isinstance(element, list):
        return [_ungroup(element)]
    if isinstance(element, type) and element.__dict__.get('BYRON_OPERATOR') == (operator, element.BYRON_CLASS_ID):
        return list(element.ALTERNATIVES if operator == '|' else element.SEQUENCE)
    return [element]


def combine_elements(operator: str, left: Any, right: Any) -> type[SElement] | Any:
    """Builds the element of `left | right` or of `left + right`.

    `|` builds an alternative, `+` a sequence. Both operands must be
    elements of a grammar, strings, or lists of one element; otherwise the
    result is `NotImplemented`, and Python goes on as usual (e.g., building a
    union type for `SElement | None`). The result is marked with the operator
    and its id, so that a later operator of the same kind splices its
    elements, until it gets a name of its own.

    Parameters
    ----------
    operator : str
        Either ``'|'`` or ``'+'``.
    left, right :
        The operands.

    Returns
    -------
    type[SElement]
        The new element, or `NotImplemented`: a frame for a sequence; for an
        alternative, a macro, a frame or a parameter (see `alternative`).
    """
    if not (_is_operand(left) and _is_operand(right)):
        return NotImplemented
    elements = _operands(operator, left) + _operands(operator, right)
    element = alternative(elements) if operator == '|' else sequence(elements)
    element.BYRON_OPERATOR = (operator, element.BYRON_CLASS_ID)
    return element


def alternative(
    alternatives: abc.Collection[FrameLike | MaybeMacro],
    *,
    name: str | None = None,
    max_instances: int | None = None,
    extra_parameters: dict | None = None,
    **kwargs: Any,
) -> type[SElement]:
    r"""Creates the class for an element that can have alternative forms.

    The `alternatives` is the collection of the different forms, which are
    atomic and equally probable. The alternative is of the same kind as its
    forms, and can be used wherever they can:

    * only macros: a `MacroAlternative`, i.e., a macro;
    * only parameters: a `ParameterAlternative`, i.e., a parameter;
    * at least one frame: a `FrameAlternative`, i.e., a frame, whose other
      forms may be macros.

    Parameters cannot be mixed with macros or frames. A string is a fixed
    parameter if the other forms are parameters, and a fixed macro otherwise.
    A set of alternatives is ordered by text or by id, so that it is the same
    in every run. ``A | B | C`` is a shorthand for
    ``alternative([A, B, C])``, and ``A | [B | C]`` for
    ``alternative([A, alternative([B, C])])``.

    The `name` identifies the alternative, allowing to refer to it in other
    portions of the code.

    The `parameters` is a dictionary of parameters that are made available to
    the alternative and to all its successors in the syntactic tree. The
    options do not apply to an alternative of parameters.

    Parameters
    ----------
    alternatives : collection
        the possible alternatives.
    name : str, optional
        the name of the alternative.
    max_instances : int, optional
        maximum number of instances of the given alternative
    extra_parameters : dict, optional
        dictionary of parameters.
    **kwargs :
        extra parameters, whose names start with '_', e.g., ``_order=1``;
        any other keyword fails a paranoia check.

    Returns
    -------
    type[SElement]
        The class of a macro, of a frame or of a parameter.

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

    A macro with a parameter that is either a number or a register

    >>> register = choice_parameter(['ax', 'bx'])
    >>> add = macro('add {x}', x=integer_parameter(0, 256) | register)

    References
    ----------
    .. [1] https://en.wikipedia.org/wiki/Backus%E2%80%93Naur_form
    """

    def _debug_hints() -> bool:
        """Warns when the alternatives may have been meant as parameters."""
        if all(isinstance(a, str) for a in elements):
            syntax_warning_hint(
                "An alternative of strings is an alternative of macros"
                + f" — did you mean the parameter 'choice_parameter({elements!r})'?",
                stacklevel_offset=1,
            )
        return True

    # NOTE[GX]: the alternative is of the kind of its elements: it was always
    # a frame, which turned a parameter into a macro (25-dec-2026)
    elements = [_ungroup(a) for a in _sorted_set(alternatives)]
    assert check_valid_length(elements, 1)
    if any(isinstance(e, type) and issubclass(e, ParameterABC) for e in elements):
        assert all(isinstance(e, str) or issubclass(e, ParameterABC) for e in elements), (
            f"{PARANOIA_TYPE_ERROR}: alternative of parameters and other elements {elements!r}:"
            + " expected only parameters and strings"
            + " — write a parameter in a macro to mix it with macros or frames"
        )
        assert name is None and max_instances is None and not extra_parameters and not kwargs, (
            f"{PARANOIA_VALUE_ERROR}: alternative of parameters with options: expected only the alternatives"
            + " — set the options in the macro or in the frame that contains it"
        )
        return _parameter_alternative(tuple(as_parameter(e) for e in elements))
    assert _debug_hints()
    cooked_alternatives = cook_selement_list(elements)
    # NOTE[GX]: `_` keywords are extra parameters, any other one is an error
    # (20-dec-2026)
    cooked_extra_parameters = cook_extra_parameters(extra_parameters, kwargs)
    assert check_valid_type(cooked_alternatives, abc.Collection)
    assert all(check_valid_types(a, FrameABC, Macro, subclass=True) for a in cooked_alternatives)
    macros = [a for a in cooked_alternatives if issubclass(a, Macro)]
    if len(macros) == len(cooked_alternatives):
        T = _macro_alternative(tuple(macros), cooked_extra_parameters, max_instances)
    else:
        T = _frame_alternative(tuple(cooked_alternatives), cooked_extra_parameters, max_instances)
    if max_instances:
        T.add_node_check(partial(_check_instances_number, max_instances=max_instances))

    if name:
        T._patch_info(custom_class_id=name)
    else:
        T._patch_info(name="MacroAlternative#" if issubclass(T, Macro) else "FrameAlternative#")

    _add_to_directory(T)
    return T


def _macro_alternative(
    alternatives: tuple[type[Macro], ...], extra_parameters: dict, max_instances: int | None
) -> type[MacroAlternative]:
    """Returns the class of a macro that takes one of several forms."""

    class T(MacroAlternative):
        """The alternative of macros built by `alternative`."""

        __slots__ = []  # Preventing the automatic creation of __dict__

        ALTERNATIVES = alternatives
        OWN_EXTRA_PARAMETERS = extra_parameters
        MAX_INSTANCES = max_instances

    return T


def _frame_alternative(
    alternatives: tuple[type[SElement], ...], extra_parameters: dict, max_instances: int | None
) -> type[FrameABC]:
    """Returns the class of a frame that expands to one of its forms."""

    class T(FrameAlternative, FrameABC):
        """The alternative frame built by `alternative`."""

        __slots__ = []  # Preventing the automatic creation of __dict__

        ALTERNATIVES = alternatives
        EXTRA_PARAMETERS = extra_parameters
        MAX_INSTANCES = max_instances

        def __init__(self) -> None:
            super().__init__()

        @property
        def successors(self) -> list[type[SElement]]:
            """Returns a randomly chosen alternative."""
            return [rrandom.choice(T.ALTERNATIVES)]

    return T


def sequence(
    seq: abc.Sequence[FrameLike | MaybeMacro],
    *,
    name: str | None = None,
    max_instances: int | None = None,
    extra_parameters: dict | None = None,
    **kwargs: Any,
) -> type[FrameABC]:
    """Returns a frame that expands to a sequence of elements, in order.

    ``A + B + C`` is a shorthand for ``sequence([A, B, C])``.
    """
    cooked_seq = cook_selement_list([_ungroup(e) for e in seq])
    # NOTE[GX]: `_` keywords are extra parameters, any other one is an error
    # (20-dec-2026)
    cooked_extra_parameters = cook_extra_parameters(extra_parameters, kwargs)

    class T(FrameSequence, FrameABC):
        """The sequence frame built by `sequence`."""

        __slots__ = []  # Preventing the automatic creation of __dict__

        SEQUENCE = tuple(cooked_seq)
        EXTRA_PARAMETERS = cooked_extra_parameters
        MAX_INSTANCES = max_instances

        def __init__(self) -> None:
            super().__init__()

        @property
        def successors(self) -> list[type[SElement]]:
            """Returns the elements of the sequence."""
            return list(T.SEQUENCE)

    if max_instances:
        T.add_node_check(partial(_check_instances_number, max_instances=max_instances))

    if name:
        T._patch_info(custom_class_id=name)
    elif len(cooked_seq) == 1:
        T._patch_info(name="SingleFrame#")
    else:
        T._patch_info(name="FrameSequence#")

    _add_to_directory(T)
    return T


def bunch(
    pool: MaybeMacro | abc.Collection[FrameLike | MaybeMacro],
    size: tuple[int, int, int] | tuple[int, int] | int = 1,
    *,
    name: str | None = None,
    max_instances: int | None = None,
    weights: Sequence[int] | None = None,
    separator: str | None = None,
    extra_parameters: dict | None = None,
    **kwargs: Any,
) -> type[FrameABC]:
    """Returns a frame that expands to a bunch of macros drawn from a pool."""

    def _debug_hints() -> bool:
        """Warns about the likely mistakes in the size of the bunch."""
        if not isinstance(original_size, int) and size[0] + 1 == size[1]:
            syntax_warning_hint(
                f"Ranges are half open: the size of this macro bunch is always {size[0]}"
                + f" — did you mean 'size={size[0]}'?",
                stacklevel_offset=1,
            )
        if len(pool) > len(set(pool)):
            syntax_warning_hint(
                "Found duplicate macros in pool — considering using 'weights'",
                stacklevel_offset=1,
            )
        return True

    assert check_valid_types(size, int, abc.Collection)
    # NOTE[GX]: a string is a macro, cast by `as_macro`, both as the whole
    # pool and as an element of it; it is checked first, as a `str` is a
    # collection too (20-dec-2026)
    if isinstance(pool, str) or (isinstance(pool, type) and issubclass(pool, Macro)):
        pool = [pool]
    pool = [as_macro(e) if isinstance(e, str) else e for e in map(_ungroup, _sorted_set(pool))]
    # NOTE[GX]: a pool that mixes frames and macros was rejected; each macro
    # now becomes a sequence of one macro, and the bunch a frame bunch, which
    # all operators already handle (20-dec-2026)
    if any(issubclass(e, FrameABC) for e in pool) and any(issubclass(e, Macro) for e in pool):
        pool = [as_frame(e) if issubclass(e, Macro) else e for e in pool]
    assert not pool or any(check_valid_type(t, SElement, subclass=True) for t in pool)
    assert check_valid_length(pool, 1)

    original_size = size
    if isinstance(size, int):
        size = (size, size + 1)
    else:
        assert len(size) == 2 or len(size) == 3, (
            f"{PARANOIA_VALUE_ERROR}: Not a half open range [min, max) with optional initial"
        )
    assert 0 <= size[0] < size[1], f"{PARANOIA_VALUE_ERROR}: Min size is {size[0]} and max size is {size[1] - 1}"
    assert len(size) != 3 or size[0] <= size[2] < size[1], (
        f"{PARANOIA_VALUE_ERROR}: Initial size {size[2]} is not in [{size[0]}, {size[1]})"
    )

    assert _debug_hints()
    # NOTE[GX]: `_` keywords are extra parameters, any other one is an error
    # (20-dec-2026)
    cooked_extra_parameters = cook_extra_parameters(extra_parameters, kwargs)

    if weights is None:
        weights = [1] * len(pool)
    else:
        assert len(weights) == len(pool), f"{PARANOIA_VALUE_ERROR}: Number of weights non coherent with pool size"

    if all(issubclass(e, Macro) for e in pool):
        class_type = MacroBunch
    elif all(issubclass(e, FrameABC) for e in pool):
        class_type = FrameBunch
    else:
        assert False, (
            f"{PARANOIA_VALUE_ERROR}: invalid element in pool: expected frames, macros or strings"
            + " — for a choice of parameters, write an alternative, e.g., 'P1 | P2'"
        )

    class T(class_type, FrameABC):
        """The bunch frame built by `bunch`."""

        SIZE = size
        POOL = tuple(sum(([m] * w for m, w in zip(pool, weights)), start=list()))
        EXTRA_PARAMETERS = cooked_extra_parameters
        MAX_INSTANCES = max_instances
        SEPARATOR = separator

        __slots__ = []  # Preventing the automatic creation of __dict__

        def __init__(self) -> None:
            super().__init__()

        @property
        def successors(self) -> list[type[SElement]]:
            """Returns as many macros as the size says, drawn from the pool."""
            if len(size) == 3:
                n_macros = size[2]
            else:
                n_macros = rrandom.random_int(T.SIZE[0], T.SIZE[1])
            return [rrandom.choice(T.POOL) for _ in range(n_macros)]

    T.add_node_check(partial(_check_out_degree, min_=size[0], max_=size[1]))
    if max_instances:
        T.add_node_check(partial(_check_instances_number, max_instances=max_instances))

    # White parentheses: ⦅ ⦆  (U+2985, U+2986)
    if class_type == MacroBunch:
        t = 'Macro'
    elif class_type == FrameBunch:
        t = 'Frame'
    else:
        assert False, f"{PARANOIA_TYPE_ERROR}: {class_type} is not a valid class type"

    if name:
        T._patch_info(custom_class_id=name)
    elif size == (1, 2):
        T._patch_info(name=f'Single{t}#')
    elif size[1] - size[0] == 1:
        T._patch_info(name=f'{t}Array#')
    else:
        T._patch_info(name=f'{t}Bunch#')

    _add_to_directory(T)
    return T


def _add_to_directory(frame: type[FrameABC] | type[MacroAlternative]) -> None:
    """Adds a new frame to `SE_DIRECTORY`, unless its name is taken.

    Frames are looked up by name, e.g., by `global_reference('proc')`, so
    two frames with the same name cannot coexist, and a frame cannot be
    defined again. Automatic names are unique, so only the names given by
    the user can clash. Alternatives of macros may have a name, too.

    Raises
    ------
    ByronError
        If a frame with the same name is already in `SE_DIRECTORY`, with
        or without `-O`.
    """
    if frame in SE_DIRECTORY:
        raise ByronError(
            f"frame {frame.BYRON_CLASS_ID!r} is already defined: expected a new name"
            + " — use another name, or restart the process (e.g., the kernel of the notebook) to define it again"
        )
    SE_DIRECTORY.add(frame)


def _check_instances_number(node_ref: NodeReference, max_instances: int) -> bool:
    """Checks that the frame appears at most `max_instances` times."""
    element = type(node_ref.selement)
    return (
        sum(1 for _ in select_nodes(node_ref.graph, element=element, include_zero=True, order='genome'))
        <= max_instances
    )


def _check_out_degree(node_ref: NodeReference, min_: int, max_: int) -> bool:
    """Checks that the out degree of the node is in [`min_`, `max_`)."""
    return min_ <= node_ref.out_degree < max_
