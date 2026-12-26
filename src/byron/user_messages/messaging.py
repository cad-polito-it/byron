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

__all__ = [
    'deprecation_warning',
    'known_bug_warning',
    'logger',
    'performance_warning',
    'runtime_warning',
    'syntax_warning',
    'syntax_warning_hint',
    'user_warning',
]

import sys
import warnings

# NOTE[GX]: the logger, its handler and hesitant_log moved to byron.logging,
# which shares the console with the progress bars (16-dec-2026)
from byron.global_symbols import PARANOIA_SYSTEM_ERROR, notebook_mode, test_mode
from byron.logging import hesitant_log, logger

BASE_STACKLEVEL = 3


class ByronPerformanceWarning(RuntimeWarning):
    """Warns about code that is likely to be slow."""

    pass


class ByronFriendlyWarning(SyntaxWarning):
    """Warns about syntax that is legal but probably a mistake."""

    pass


# NOTE[GX]: new category, for the features with known bugs that should not
# be used (20-dec-2026)
class ByronKnownBugWarning(UserWarning):
    """Warns about the use of a function that has known bugs."""

    pass


def _indent_msg(message: str) -> str:
    """Indents a message to make it stand out of the warning header."""
    return "\n  " + message.replace("\n", "\n  ")


def performance_warning(message: str, stacklevel_offset: int = 0) -> bool:
    """Issues a performance warning; always returns `True`."""
    warnings.warn(
        f"{_indent_msg(message)}",
        ByronPerformanceWarning,
        stacklevel=BASE_STACKLEVEL + stacklevel_offset,
    )
    return True


def runtime_warning(message: str, stacklevel_offset: int = 0) -> bool:
    """Issues a runtime warning; always returns `True`."""
    warnings.warn(f"{_indent_msg(message)}", RuntimeWarning, stacklevel=BASE_STACKLEVEL + stacklevel_offset)
    return True


def user_warning(message: str, stacklevel_offset: int = 0) -> bool:
    """Issues a user warning; always returns `True`."""
    warnings.warn(f"{_indent_msg(message)}", UserWarning, stacklevel=BASE_STACKLEVEL + stacklevel_offset)
    return True


def syntax_warning(message: str, stacklevel_offset: int = 0) -> bool:
    """Issues a syntax warning; always returns `True`."""
    warnings.warn(f"{_indent_msg(message)}", SyntaxWarning, stacklevel=BASE_STACKLEVEL + stacklevel_offset)
    return True


def deprecation_warning(message: str, stacklevel_offset: int = 0) -> bool:
    """Issues a deprecation warning; always returns `True`."""
    warnings.warn(
        f"{_indent_msg(message)}",
        DeprecationWarning,
        stacklevel=BASE_STACKLEVEL + stacklevel_offset,
    )
    return True


def known_bug_warning(function: str, stacklevel_offset: int = 0) -> bool:
    """Issues a known-bug warning; always returns `True`."""
    warnings.warn(
        f"{_indent_msg(function + ' has known bugs and should not be used')}",
        ByronKnownBugWarning,
        stacklevel=BASE_STACKLEVEL + stacklevel_offset,
    )
    return True


def syntax_warning_hint(message: str, stacklevel_offset: int = 0) -> bool:
    """Shows a friendly suggestion about a likely mistake in the grammar.

    Suggestions are `ByronFriendlyWarning`s, shown once per location and
    never under test; they are meant to be called inside an `assert`, so they
    are never shown with `-O`. The first one is followed by a note on how to
    silence them with a warnings filter.

    Returns
    -------
    bool
        Always True, for the `assert`.
    """
    # NOTE[GX]: shown whatever the level of the logger, silenced with a warnings
    # filter; the note says how (15-dec-2026)
    if not test_mode:
        warnings.warn(
            f"{_indent_msg(message)}",
            ByronFriendlyWarning,
            stacklevel=BASE_STACKLEVEL + stacklevel_offset,
        )
        silence_hint = (
            "\n  To silence the friendly suggestions:"
            + " warnings.filterwarnings('ignore', category=byron.ByronFriendlyWarning)"
        )
        if not notebook_mode:
            warnings.warn(silence_hint, ByronFriendlyWarning)
    return True


#############################################################################
# CUSTOMIZATIONS

# Avoid excessive warnings...
if not sys.warnoptions:
    warnings.filterwarnings('once', category=ByronPerformanceWarning, module='byron')
    warnings.filterwarnings('once', category=ByronFriendlyWarning, module='byron')
    # warnings.filterwarnings('once', category=SyntaxWarning, module='byron')


assert logger.__dict__ and 'hesitant_log' not in logger.__dict__, (
    f"{PARANOIA_SYSTEM_ERROR}: {logger} has already the attribute 'hesitant_log'"
)
logger.hesitant_log = hesitant_log
assert logger.__dict__ and 'hesitant_log' in logger.__dict__, (
    f"{PARANOIA_SYSTEM_ERROR}: cannot register attribute 'hesitant_log' in {logger}"
)
