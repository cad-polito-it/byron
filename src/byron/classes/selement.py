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

"""THE FIRST ONE IS FOR THE DEFINING CLASSES AND THE SECOND ONE IS FOR THE
DEFINING METACLASS."""

# NOTE[GX]: Required for Python 3.13 compatibility (26-dec-2026)
from __future__ import annotations

__all__ = ['SElement', 'SElementMeta']

from collections.abc import Callable, Sequence
from typing import TYPE_CHECKING, Any

from byron import logging as byron_logging
from byron.classes.ids import IDS
from byron.global_symbols import PARANOIA_VALUE_ERROR, SE_DIRECTORY, SYNTAX
from byron.user_messages import ByronError

if TYPE_CHECKING:
    from byron.classes.node_reference import NodeReference


class SElementMeta(type):
    """Metaclass for all SElements. Allows comparisons with strings"""

    BYRON_CLASS_ID: str
    BYRON_CLASS_NAME: str
    BYRON_CLASS_TAGS: tuple[str]
    FORCED_PARENT: type | str | None

    _directory = set()

    # Chaining @classmethod and @property was deprecated in Python 3.11 and
    # completely removed in Python 3.13.
    @property
    def name(cls) -> str:
        """The name of the element, i.e., the name of its class."""
        return cls.__name__

    def __new__(cls, name: str, *args: Any, **kwargs: Any) -> type:
        # new_cls = super(SElementMeta, cls).__new__(cls, name, *args, **kwargs)
        new_cls = super().__new__(cls, name, *args, **kwargs)
        new_cls.BYRON_CLASS_NAME = name
        # NOTE[GX]: a counter, not a uuid1, so that the ids are the same from
        # run to run (17-dec-2026)
        new_cls.BYRON_CLASS_ID = f'⎨{name}${IDS.next("selement")}⎬'
        new_cls.BYRON_CLASS_TAGS = tuple()
        new_cls.FORCED_PARENT = None
        return new_cls

    def __eq__(cls, other: object) -> bool:
        # print(
        #     f"SElementMeta.__eq__:: cls: {cls} ({cls!r})"
        #     + f" =?= other: {other} ({other!r})"
        # )
        if isinstance(other, str):
            # other is a string, let's do the magic
            return cls.BYRON_CLASS_ID == other
        elif not isinstance(other, type):
            # other is an object
            return False
        elif not issubclass(other, SElement):
            # other is a class, but not an SElement
            return False
        else:
            return cls.BYRON_CLASS_ID == other.BYRON_CLASS_ID

    def __hash__(cls) -> int:
        return hash(cls.BYRON_CLASS_ID)

    # NOTE[GX]: a math-like notation for the grammar: `A | B` is an
    # alternative and `A + B` a sequence (it was `A - B`); operands that are
    # not elements of the grammar fall back to Python, e.g., `SElement | None`
    # is still a union (25-dec-2026)
    def __or__(cls, other: Any) -> Any:
        """Builds the alternative of the operands (see `combine_elements`)."""
        from byron.grammar.frame import combine_elements

        frame = combine_elements('|', cls, other)
        return frame if frame is not NotImplemented else super().__or__(other)

    def __ror__(cls, other: Any) -> Any:
        """Builds the alternative of the operands (see `combine_elements`)."""
        from byron.grammar.frame import combine_elements

        frame = combine_elements('|', other, cls)
        return frame if frame is not NotImplemented else super().__ror__(other)

    def __add__(cls, other: Any) -> Any:
        """Builds the sequence of the two operands (see `combine_elements`)."""
        from byron.grammar.frame import combine_elements

        return combine_elements('+', cls, other)

    def __radd__(cls, other: Any) -> Any:
        """Builds the sequence of the two operands (see `combine_elements`)."""
        from byron.grammar.frame import combine_elements

        return combine_elements('+', other, cls)

    def __repr__(cls) -> str:
        return cls.BYRON_CLASS_NAME

    def baptize(cls, name: str) -> None:
        """Gives the class a custom name, which becomes its id as well.

        The class can then be referenced by that string, e.g., in
        `global_reference(target='name')`. If the class is in `SE_DIRECTORY`,
        the set in which frames are looked up by name, it is listed again
        under its new id, since the set hashes the classes by their ids.
        Giving a class its own name again does nothing.

        Parameters
        ----------
        name : str
            The new name and id of the class.

        Raises
        ------
        ByronError
            If another element of `SE_DIRECTORY` already has that name, with
            or without `-O`.
        """
        if cls.BYRON_CLASS_ID == name:
            return
        if any(e == name for e in SE_DIRECTORY):  # `==`: an element equals its id
            raise ByronError(
                f"name {name!r} is already taken: expected a new name"
                + " — use another name, or restart the process (e.g., the kernel of the notebook) to define it again"
            )
        listed = any(e is cls for e in SE_DIRECTORY)
        if listed:
            # a rebuild, not `remove`, works even if the id was changed before
            others = {e for e in SE_DIRECTORY if e is not cls}
            SE_DIRECTORY.clear()
            SE_DIRECTORY.update(others)
        cls._patch_info(custom_class_id=name)
        if listed:
            SE_DIRECTORY.add(cls)

    def _patch_info(
        cls,
        *,
        name: str | None = None,
        kind: str | None = None,
        tag: str | Sequence[str] = (),
        custom_class_id: str | None = None,
    ) -> None:
        """Patches the metadata of the class (name, kind, tags, class id)."""
        from byron.classes.frame import FrameABC
        from byron.classes.macro import Macro
        from byron.classes.parameter import ParameterABC

        if custom_class_id:
            cls.BYRON_CLASS_ID = custom_class_id
            B = '❰❱'
            assert not name, f"{PARANOIA_VALUE_ERROR}: Cannot specify 'name' if 'custom_class_id'"
            name = custom_class_id
        else:
            B = '❬❭'

        if not name:
            name = cls.__name__
        if name[-1] == '#':
            name += str(IDS.next(f'name:{name}'))  # NOTE[GX]: see ids.py (17-dec-2026)

        if issubclass(cls, Macro):
            if not kind:
                kind = 'Macro'
            if not tag:
                tag = SYNTAX
        elif issubclass(cls, FrameABC):
            if not kind:
                kind = 'Frame'
            if not tag:
                tag = SYNTAX
        elif issubclass(cls, ParameterABC):
            if not tag:
                tag = 'parameter'

        # kind
        if kind:
            cls.BYRON_CLASS_NAME = f'{kind}{B[0]}{name}{B[1]}'
        else:
            cls.BYRON_CLASS_NAME = name

        # tags
        if not tag:
            tag = ['byron']
        elif isinstance(tag, str):
            tag = ['byron', tag]
        else:
            tag = ['byron'] + list(tag)

        cls.BYRON_CLASS_TAGS = tuple(tag)

    def force_parent(cls, parent: type | None) -> None:
        """Forces the parent of the element in the genome."""
        cls.FORCED_PARENT = parent


class SElement(metaclass=SElementMeta):
    r"""Syntactic Element (SElement)

    SElement class is the building block of the syntax of the individual,
    the common ancestor of both `macros` and `frames`. SElements can check
    the validity of nodes references. Node checks can be added dynamically to
    any SElement class via the @classmethod `add_node_check`.

    All checks, both value- and node- ones, can be later called from an instance
    with `object.is_valid(node_reference)`. If the class does not implement node
    checks, the parameter `node_reference` can be omitted or be explicitly
    ``None``.
    """

    __slots__ = []  # Preventing the automatic creation of __dict__

    # the operator (`'|'` or `'+'`) and the id of an element built by that
    # operator, set by `combine_elements`; None for the others
    BYRON_OPERATOR: tuple[str, str] | None = None

    # these are immutable to avoid any problem with aliasing
    NODE_CHECKS: tuple[Callable] = tuple()

    def __repr__(self) -> str:
        # BRACKETS: ⁅ ⁆ 〈 〉❬ ❭
        lst = list(self.__class__.BYRON_CLASS_TAGS)
        lst.append(repr(self.__class__))
        return f'''<{'.'.join(lst)} at {hex(id(self))}>'''

    def __eq__(self, other: object) -> bool:
        return id(self) == id(other)

    def __hash__(self) -> int:
        return id(self)
        # todo shouldn't this be self??

    @classmethod
    def add_node_check(cls, function: Callable) -> None:
        """Registers a check to be run on the nodes of the element."""
        cls.NODE_CHECKS = tuple([*cls.NODE_CHECKS, function])

    def is_valid(self, node: NodeReference | None = None) -> bool:
        r"""Checks the validity of a `NodeReference` and internal attributes"""
        # for f in self.__class__.NODE_CHECKS:
        #     if not f(node):
        #         return False
        # return True
        return all(f(node) for f in self.__class__.NODE_CHECKS)

    def _is_valid_debug(self, node_ref: NodeReference) -> bool:
        """Runs the node checks, logging the ones that fail."""
        check_result = True
        for f in self.__class__.NODE_CHECKS:
            if not f(node_ref):
                byron_logging.debug("is_valid: Failed check on %s: %s", node_ref, f)
                check_result = False
        return check_result

    @property
    def shannon(self) -> list[int]:
        """The Shannon message of the element."""
        raise NotImplementedError
