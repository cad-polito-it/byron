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

__all__ = ["FrameABC", "FrameAlternative", "FrameBunch", "FrameSequence", "MacroBunch"]

from abc import abstractmethod
from collections.abc import Callable

import byron.global_symbols  # noqa: F401
from byron.classes.paranoid import Paranoid
from byron.classes.selement import SElement


class FrameABC(SElement, Paranoid):
    """Abstract base class of the frames (i.e., the structural elements).

    A frame is a sequence, an alternative, or a bunch of other elements (frames
    and macros) and defines the shape of the individuals.

    Attributes
    ----------
    DEPTH_LIMIT
        How many instances may be nested in each other, `None` for no limit.
    STRIP
        How the text of the subtree is processed, `None` to leave it as it is.
    """

    __slots__ = ['_checks']  # Preventing the automatic creation of __dict__

    # how many instances may be nested in each other, None for no limit; set
    # by bnf, checked by _recursive_unroll
    DEPTH_LIMIT: int | None = None

    # NOTE[GX]: how the text of the subtree is processed, set by bnf and used by
    # Individual._dump_frame_list; the values are those of a frame parameter
    # (26-dec-2026)
    STRIP: str | Callable[[str], str] | None = None

    def __init__(self) -> None:
        super().__init__()
        self._checks = list()

    def __str__(self) -> str:
        return self.__class__.__name__

    @property
    def valid(self) -> bool:
        """Tells whether the frame is valid."""
        # TODO!
        return True

    @property
    @abstractmethod
    def successors(self) -> list[type[SElement]]:
        """Returns the elements that may follow the frame."""
        pass

    def run_paranoia_checks(self) -> bool:
        """Runs the paranoia checks of the frame."""
        return super().run_paranoia_checks()

    @property
    def shannon(self) -> list[int]:
        """Returns the Shannon message of the frame."""
        return [hash(self.__class__)]


class FrameSequence:
    r"""Empty class to mark frames of type "Sequence"

    See Also
    --------
    `sequence` factory function
    """

    __slots__ = []  # Preventing the automatic creation of __dict__


class FrameAlternative:
    r"""Empty class to mark frames of type "Alternative"

    At least one of the alternatives is a frame: an alternative of macros is
    a `MacroAlternative`, and one of parameters a `ParameterAlternative`.

    See Also
    --------
    `alternative` factory function
    """

    __slots__ = []  # Preventing the automatic creation of __dict__


class MacroBunch:
    r"""Empty class to mark frames of type "MacroBunch"

    See Also
    --------
    `bunch` factory function
    """

    __slots__ = []  # Preventing the automatic creation of __dict__

    SEPARATOR: str | None = None  # Separator string inserted between child elements


class FrameBunch:
    r"""Empty class to mark frames of type "FrameBunch"

    See Also
    --------
    `bunch` factory function
    """

    __slots__ = []  # Preventing the automatic creation of __dict__

    SEPARATOR: str | None = None  # Separator string inserted between child elements
