###################################|###|####################################
#   _____                          |   |                                   #
#  |  __ \--.--.----.-----.-----.  |===|  This file is part of Byron, an   #
#  |  __ <  |  |   _|  _  |     |  |___|  evolutionary source-code fuzzer. #
#  |____/ ___  |__| |_____|__|__|   ).(   Version 0.8a1 "Don Juan"         #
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

__all__ = [
    'deprecation_warning',
    'logger',
    'performance_warning',
    'runtime_warning',
    'syntax_warning',
    'syntax_warning_hint',
    'user_warning',
]

import logging
import sys
import time
import warnings

from byron.global_symbols import *

BASE_STACKLEVEL = 3


class ByronPerformanceWarning(RuntimeWarning):
    pass


class ByronFriendlyWarning(SyntaxWarning):
    pass


def _indent_msg(message):
    return "\n  " + message.replace("\n", "\n  ")


def performance_warning(message: str, stacklevel_offset: int = 0) -> bool:
    warnings.warn(f"{_indent_msg(message)}", ByronPerformanceWarning, stacklevel=BASE_STACKLEVEL + stacklevel_offset)
    return True


def runtime_warning(message: str, stacklevel_offset: int = 0) -> bool:
    warnings.warn(f"{_indent_msg(message)}", RuntimeWarning, stacklevel=BASE_STACKLEVEL + stacklevel_offset)
    return True


def user_warning(message: str, stacklevel_offset: int = 0) -> bool:
    warnings.warn(f"{_indent_msg(message)}", UserWarning, stacklevel=BASE_STACKLEVEL + stacklevel_offset)
    return True


def syntax_warning(message: str, stacklevel_offset: int = 0) -> bool:
    warnings.warn(f"{_indent_msg(message)}", SyntaxWarning, stacklevel=BASE_STACKLEVEL + stacklevel_offset)
    return True


def deprecation_warning(message: str, stacklevel_offset: int = 0) -> bool:
    warnings.warn(f"{_indent_msg(message)}", DeprecationWarning, stacklevel=BASE_STACKLEVEL + stacklevel_offset)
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
    # Claude [15-dec-2026]: shown whatever the level of the logger, silenced
    # with a warnings filter; the note says how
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

assert "logger" not in globals(), f"{PARANOIA_SYSTEM_ERROR}: byron logger already initialized"
logging.basicConfig()  # Initialize logging
logger = logging.getLogger('byron')
logger.propagate = False

assert 'logger' in globals(), f"{PARANOIA_SYSTEM_ERROR}: byron logger not initialized"

# Alternative symbols: ⍄ ┊

if notebook_mode:
    console_handler = logging.StreamHandler()
    console_formatter = logging.Formatter('%(levelname)s ▷ %(message)s')
else:
    from rich import console as rich_console
    from rich import highlighter as rich_highlighter
    from rich import logging as rich_logging

    # console_handler = logging.StreamHandler()
    # console_handler.setFormatter(console_formatter)
    console_handler = rich_logging.RichHandler(
        log_time_format='%H:%M:%S',  # '%H:%M:%S.%f'
        omit_repeated_times=False,
        show_path=False,
        markup=True,
        highlighter=rich_highlighter.NullHighlighter(),
        keywords=['▷'],
        console=rich_console.Console(width=120) if debug_mode else None,
    )
    console_formatter = logging.Formatter('▷ %(message)s')

    # import os
    #
    # from icecream import ic
    #
    # ic(os.environ)

console_handler.setFormatter(console_formatter)
logger.handlers = [console_handler]

if test_mode:
    logger.setLevel(logging.WARNING)
elif notebook_mode or __debug__:
    logger.setLevel(logging.DEBUG)
else:
    logger.setLevel(logging.INFO)

# Avoid excessive warnings...
if not sys.warnoptions:
    warnings.filterwarnings('once', category=ByronPerformanceWarning, module='byron')
    warnings.filterwarnings('once', category=ByronFriendlyWarning, module='byron')
    # warnings.filterwarnings('once', category=SyntaxWarning, module='byron')


def hesitant_log(lapse: float, level: int, *args, **kwargs):
    now = time.time()
    if now - LOG_LAPSES[level] >= lapse:
        logger.log(level, *args, **kwargs)
        LOG_LAPSES[level] = now


assert logger.__dict__ and 'hesitant_log' not in logger.__dict__, (
    f"PANIC: {logger} has already the attribute 'hesitant_log'"
)
logger.hesitant_log = hesitant_log
assert logger.__dict__ and 'hesitant_log' in logger.__dict__, (
    f"PANIC: cannot register attribute 'hesitant_log' in {logger}"
)
