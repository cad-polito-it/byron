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

__all__ = ["alternative", "bunch", "sequence"]

from collections import abc
from collections.abc import Sequence
from functools import partial
from typing import Any

from byron.classes.frame import *
from byron.classes.macro import Macro
from byron.classes.node_reference import NodeReference
from byron.classes.selement import SElement
from byron.framework.macro import MaybeMacro, as_macro
from byron.framework.utilities import cook_extra_parameters, cook_selement_list
from byron.global_symbols import *
from byron.global_symbols import PARANOIA_TYPE_ERROR, PARANOIA_VALUE_ERROR
from byron.randy import rrandom
from byron.user_messages import *


def alternative(
    alternatives: abc.Collection[type[SElement] | MaybeMacro],
    *,
    name: str | None = None,
    max_instances: int | None = None,
    extra_parameters: dict | None = None,
    **kwargs: Any,
) -> type[FrameABC]:
    r"""Creates the class for a frame that can have alternative forms.

    An ``alternative`` is a frame that can take different forms,

    The `alternatives` is the collection of different forms, either ``FrameABC``
    or `Macro`. The different forms are atomic and equally probable.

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
    cooked_alternatives = cook_selement_list(alternatives)
    # NOTE[CC]: `_` keywords are extra parameters, any other one is an error
    # (20-dec-2026)
    cooked_extra_parameters = cook_extra_parameters(extra_parameters, kwargs)
    assert check_valid_type(cooked_alternatives, abc.Collection)
    assert all(check_valid_types(a, FrameABC, Macro, subclass=True) for a in cooked_alternatives)
    assert check_valid_length(cooked_alternatives, 1)

    class T(FrameAlternative, FrameABC):
        ALTERNATIVES = tuple(cooked_alternatives)
        EXTRA_PARAMETERS = cooked_extra_parameters
        MAX_INSTANCES = max_instances

        def __init__(self) -> None:
            super().__init__()

        @property
        def successors(self) -> list[type[SElement]]:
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
    seq: abc.Sequence[type[SElement] | MaybeMacro],
    *,
    name: str | None = None,
    max_instances: int | None = None,
    extra_parameters: dict | None = None,
    **kwargs: Any,
) -> type[FrameABC]:
    cooked_seq = cook_selement_list(seq)
    # NOTE[CC]: `_` keywords are extra parameters, any other one is an error
    # (20-dec-2026)
    cooked_extra_parameters = cook_extra_parameters(extra_parameters, kwargs)

    class T(FrameSequence, FrameABC):
        SEQUENCE = tuple(cooked_seq)
        EXTRA_PARAMETERS = cooked_extra_parameters
        MAX_INSTANCES = max_instances

        def __init__(self) -> None:
            super().__init__()

        @property
        def successors(self) -> list[type[SElement]]:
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
    pool: MaybeMacro | abc.Collection[type[SElement] | MaybeMacro],
    size: tuple[int, int, int] | tuple[int, int] | int = 1,
    *,
    name: str | None = None,
    max_instances: int | None = None,
    weights: Sequence[int] | None = None,
    separator: str | None = None,
    extra_parameters: dict | None = None,
    **kwargs: Any,
) -> type[FrameABC]:
    def _debug_hints() -> bool:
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
    pool = [as_macro(e) if isinstance(e, str) else e for e in pool]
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
        assert False, f"{PARANOIA_VALUE_ERROR}: Mixed Frame/Macro bunches are not yet supported"

    class T(class_type, FrameABC):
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
    # NOTE[CC]: fix M20, stop also under -O, where the old
    # definition was silently kept and used (18-dec-2026)
    if frame in SE_DIRECTORY:
        raise ByronError(
            f"frame {frame.BYRON_CLASS_ID!r} is already defined: expected a new name"
            + " — use another name, or restart the process (e.g., the kernel of the notebook) to define it again"
        )
    SE_DIRECTORY.add(frame)


def _check_instances_number(node_ref: NodeReference, max_instances: int) -> bool:
    return (
        len([se for n, se in node_ref.graph.nodes(data='_selement') if type(se) == type(node_ref.selement)])
        <= max_instances
    )


def _check_out_degree(node_ref: NodeReference, min_: int, max_: int) -> bool:
    return min_ <= node_ref.out_degree < max_
