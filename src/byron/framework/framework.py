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

__all__ = ["FrameLike", "alternative", "as_frame", "bunch", "sequence"]

from collections import abc
from collections.abc import Sequence
from functools import partial
from typing import Any

from byron.classes.frame import FrameABC, FrameAlternative, FrameBunch, FrameSequence, MacroBunch
from byron.classes.macro import Macro
from byron.classes.node_reference import NodeReference
from byron.classes.readymade_frames import SELF
from byron.classes.readymade_macros import MacroZero
from byron.classes.selement import SElement
from byron.framework.macro import MaybeMacro, as_macro
from byron.framework.utilities import cook_extra_parameters, cook_selement_list
from byron.global_symbols import PARANOIA_TYPE_ERROR, PARANOIA_VALUE_ERROR, SE_DIRECTORY
from byron.randy import rrandom
from byron.tools.selector import select_nodes
from byron.user_messages import ByronError, check_valid_length, check_valid_type, check_valid_types, syntax_warning_hint

# NOTE[CC]: a math-like notation for frames: a list or a tuple is a sequence,
# a set an alternative, `A - B` a sequence and `A | B` an alternative
# (20-dec-2026)
type FrameLike = type[SElement] | str | list | tuple | set | frozenset
"""An element of the framework, or something cast to one: a string is a
fixed macro, a list or a tuple a sequence, a set an alternative."""

# The classes that may appear in annotations, as in `SElement | None`: they
# are not elements of a framework, and `|` keeps building a union type
_ABSTRACT_ELEMENTS = (SElement, Macro, FrameABC, MacroZero, SELF)

# The sequences of one macro made by `as_frame`, one per macro
_UPSCALED_MACROS: dict[type[Macro], type[FrameABC]] = dict()


def _is_frame_like(element: object) -> bool:
    """Tells whether an element can be an operand of `|` and `-`."""
    if isinstance(element, (str, list, tuple, set, frozenset)):
        return True
    return (
        isinstance(element, type)
        and issubclass(element, (Macro, FrameABC))
        and not any(element is a for a in _ABSTRACT_ELEMENTS)
    )


def _sort_key(element: object) -> tuple:
    """Gives a key that orders the elements of a set the same in every run.

    Sets iterate in hash order, and the hash of a string changes from run to
    run (`PYTHONHASHSEED`): strings are ordered by their text, classes by
    their ids, which are the same from run to run, and tuples and frozensets
    by the keys of their elements.
    """
    if isinstance(element, str):
        return 0, element
    if isinstance(element, type) and issubclass(element, SElement):
        return 1, element.BYRON_CLASS_ID
    if isinstance(element, tuple):
        return 2, tuple(_sort_key(e) for e in element)
    if isinstance(element, frozenset):
        return 3, tuple(sorted(_sort_key(e) for e in element))
    return 4, repr(element)


def _sorted_set(elements: abc.Collection) -> list:
    """Lists the elements of a set in an order that does not change."""
    if isinstance(elements, (set, frozenset)):
        return sorted(elements, key=_sort_key)
    return list(elements)


def _cast_nested(element: Any) -> Any:
    """Casts a list or a tuple to a sequence, and a set to an alternative.

    Anything else is returned as it is, and checked by the factory.
    """
    if isinstance(element, (list, tuple)):
        return sequence(list(element))
    if isinstance(element, (set, frozenset)):
        return alternative(_sorted_set(element))
    return element


def as_frame(element: FrameLike) -> type[FrameABC]:
    """Casts an element of the framework to a frame.

    A frame is returned as it is. A macro, or a string, which is cast to a
    fixed macro by `as_macro`, becomes a sequence of one macro: the same
    macro always gives the same sequence. A list or a tuple becomes a
    sequence, and a set an alternative, its elements ordered by text or by
    id, so that the alternative is the same in every run.

    Parameters
    ----------
    element : FrameLike
        A frame, a macro, a string, a list, a tuple or a set.

    Returns
    -------
    type[FrameABC]
        The frame class.

    Examples
    --------
    >>> as_frame('nop')  # a sequence of the fixed macro 'nop'
    >>> as_frame(['push', {'add', 'sub'}, 'pop'])
    """
    if isinstance(element, (list, tuple, set, frozenset)):
        return _cast_nested(element)
    if isinstance(element, str) or issubclass(element, Macro):
        macro_ = as_macro(element)
        if macro_ not in _UPSCALED_MACROS:
            _UPSCALED_MACROS[macro_] = sequence([macro_])
        return _UPSCALED_MACROS[macro_]
    assert check_valid_types(element, FrameABC, subclass=True)
    return element  # ty: ignore[invalid-explicit-return]


def _operands(operator: str, element: Any) -> list:
    """Lists the elements an operand brings to the frame of `operator`.

    An operand of the same kind is spliced, so that `A | B | C` is one
    alternative of three and `A - B - C` one sequence of three: a set for
    `|`, a list or a tuple for `-`, and a frame built by the same operator
    that has kept its automatic name.
    """
    if operator == '|' and isinstance(element, (set, frozenset)):
        return _sorted_set(element)
    if operator == '-' and isinstance(element, (list, tuple)):
        return list(element)
    if isinstance(element, type) and element.__dict__.get('BYRON_OPERATOR') == (operator, element.BYRON_CLASS_ID):
        return list(element.ALTERNATIVES if operator == '|' else element.SEQUENCE)
    return [element]


def combine_elements(operator: str, left: Any, right: Any) -> type[FrameABC] | Any:
    """Builds the frame of `left | right` or of `left - right`.

    `|` builds an alternative, `-` a sequence. Both operands must be
    elements of a framework, strings, lists, tuples or sets; otherwise the
    result is `NotImplemented`, and Python goes on as usual (e.g., building a
    union type for `SElement | None`). The frame is marked with the operator
    and its id, so that a later operator of the same kind splices its
    elements, until the frame gets a name of its own.

    Parameters
    ----------
    operator : str
        Either ``'|'`` or ``'-'``.
    left, right :
        The operands.

    Returns
    -------
    type[FrameABC]
        The new frame, or `NotImplemented`.
    """
    if not (_is_frame_like(left) and _is_frame_like(right)):
        return NotImplemented
    elements = _operands(operator, left) + _operands(operator, right)
    frame = alternative(elements) if operator == '|' else sequence(elements)
    frame.BYRON_OPERATOR = (operator, frame.BYRON_CLASS_ID)
    return frame


def alternative(
    alternatives: abc.Collection[FrameLike | MaybeMacro],
    *,
    name: str | None = None,
    max_instances: int | None = None,
    extra_parameters: dict | None = None,
    **kwargs: Any,
) -> type[FrameABC]:
    r"""Creates the class for a frame that can have alternative forms.

    An ``alternative`` is a frame that can take different forms,

    The `alternatives` is the collection of different forms, either ``FrameABC``
    or `Macro`. The different forms are atomic and equally probable. A string
    is a fixed macro; a nested list or tuple, a sequence; a nested set, an
    alternative. A set of alternatives is ordered by text or by id, so that
    it is the same in every run. ``A | B | C`` is a shorthand for
    ``alternative([A, B, C])``.

    The `name` identifies the frame, allowing to refer to it in other portions
    of the code.

    The `parameters` is a dictionary of parameters that are made available to
    the frame and to all its successors in the structure tree.

    Parameters
    ----------
    alternatives : collection
        the possible alternatives.
    name : str, optional
        the name of the frame.
    max_instances : int, optional
        maximum number of instances of the given frame
    extra_parameters : dict, optional
        dictionary of parameters.
    **kwargs :
        extra parameters, whose names start with '_', e.g., ``_order=1``;
        any other keyword fails a paranoia check.

    Returns
    -------
    FrameABC
        A class frame.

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

    References
    ----------
    .. [1] https://en.wikipedia.org/wiki/Backus%E2%80%93Naur_form
    """
    # NOTE[CC]: a nested list or tuple is a sequence, a nested set an
    # alternative; a set of alternatives is ordered by text or id, the same
    # in every run (20-dec-2026)
    cooked_alternatives = cook_selement_list([_cast_nested(a) for a in _sorted_set(alternatives)])
    # NOTE[CC]: `_` keywords are extra parameters, any other one is an error
    # (20-dec-2026)
    cooked_extra_parameters = cook_extra_parameters(extra_parameters, kwargs)
    assert check_valid_type(cooked_alternatives, abc.Collection)
    assert all(check_valid_types(a, FrameABC, Macro, subclass=True) for a in cooked_alternatives)
    assert check_valid_length(cooked_alternatives, 1)

    class T(FrameAlternative, FrameABC):
        """The alternative frame built by `alternative`."""

        __slots__ = []  # Preventing the automatic creation of __dict__

        ALTERNATIVES = tuple(cooked_alternatives)
        EXTRA_PARAMETERS = cooked_extra_parameters
        MAX_INSTANCES = max_instances

        def __init__(self) -> None:
            super().__init__()

        @property
        def successors(self) -> list[type[SElement]]:
            """Returns a randomly chosen alternative."""
            return [rrandom.choice(T.ALTERNATIVES)]

    if max_instances:
        T.add_node_check(partial(_check_instances_number, max_instances=max_instances))

    if name:
        T._patch_info(custom_class_id=name)
    else:
        T._patch_info(name="FrameAlternative#")

    _add_to_directory(T)
    return T


def sequence(
    seq: abc.Sequence[FrameLike | MaybeMacro],
    *,
    name: str | None = None,
    max_instances: int | None = None,
    extra_parameters: dict | None = None,
    **kwargs: Any,
) -> type[FrameABC]:
    """Returns a frame that expands to a sequence of elements, in order."""
    # NOTE[CC]: a nested list or tuple is a sequence, a nested set an
    # alternative (20-dec-2026)
    cooked_seq = cook_selement_list([_cast_nested(e) for e in seq])
    # NOTE[CC]: `_` keywords are extra parameters, any other one is an error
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
    # NOTE[CC]: a string is a macro, cast by `as_macro`, both as the whole
    # pool and as an element of it; it is checked first, as a `str` is a
    # collection too (20-dec-2026)
    if isinstance(pool, str) or (isinstance(pool, type) and issubclass(pool, Macro)):
        pool = [pool]
    pool = [as_macro(e) if isinstance(e, str) else _cast_nested(e) for e in _sorted_set(pool)]
    # NOTE[CC]: a pool that mixes frames and macros was rejected; each macro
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
    # NOTE[CC]: `_` keywords are extra parameters, any other one is an error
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
        assert False, f"{PARANOIA_VALUE_ERROR}: invalid element in pool: expected frames, macros or strings"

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


def _add_to_directory(frame: type[FrameABC]) -> None:
    """Adds a new frame to `SE_DIRECTORY`, unless its name is taken.

    Frames are looked up by name, e.g., by `global_reference('proc')`, so
    two frames with the same name cannot coexist, and a frame cannot be
    defined again. Automatic names are unique, so only the names given by
    the user can clash.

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
