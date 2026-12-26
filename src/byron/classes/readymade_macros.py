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

# NOTE[GX]: Required for Python 3.13 compatibility (26-dec-2026)
from __future__ import annotations

__all__ = ["Info", "MacroZero"]

from datetime import datetime

import byron.user_messages  # noqa: F401
from byron.classes.macro import Macro
from byron.global_symbols import __version__


class MacroZero(Macro):
    """The macro of node zero, the header of the phenotype."""

    __slots__ = []  # Preventing the automatic creation of __dict__

    # `text` adds the date and the time of the dump
    TEXT = "{_comment}" + f" Automagically written by Byron v{__version__}"
    EXTRA_PARAMETERS = dict()
    PARAMETERS = dict()

    @property
    def text(self) -> str:
        """The text of the macro, stamped with the current date and time."""
        now = datetime.today()
        return self.TEXT + f" on {now:%d-%b-%Y} at {now:%H:%M:%S}"

    @property
    def valid(self) -> bool:
        """Tells whether the macro is valid (always)."""
        return True

    @property
    def shannon(self) -> list[int]:
        """The Shannon message of the macro."""
        return [hash(self.__class__)]


class Info(Macro):
    """A macro that dumps the information about Byron and the system."""

    __slots__ = []  # Preventing the automatic creation of __dict__

    TEXT = '''{_comment} * Byron {_byron.byron}
{_comment} * Python {_byron.python}
{_comment} * NetworkX {_byron.nx}
{_comment} * System: {_byron.system}
{_comment} * Machine: {_byron.machine}'''
    PARAMETERS = dict()
    EXTRA_PARAMETERS = dict()

    _parameter_types = dict()

    @property
    def valid(self) -> bool:
        """Tells whether the macro is valid (always)."""
        return True

    @property
    def shannon(self) -> list[int]:
        """The Shannon message of the macro."""
        return [hash(self.__class__)]


MacroZero._patch_info()
Info._patch_info()
