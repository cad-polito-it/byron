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

from typing import TextIO

from byron import classes, ea, grammar, logging, operators, profiles, status, user_messages  # noqa: F401
from byron import classes as C  # noqa: F401
from byron import evaluator_ as evaluator  # noqa: F401
from byron import fitness_ as fit  # noqa: F401
from byron import fitness_ as fitness  # noqa: F401
from byron import grammar as g  # noqa: F401
from byron import operators as op  # noqa: F401
from byron.classes.node import NODE_ZERO  # noqa: F401
from byron.ea import checkpoint  # noqa: F401
from byron.fitness_log import FitnessLog as FitnessLog  # noqa: F403
from byron.global_symbols import ATTRIBUTE_PROVIDERS as ATTRIBUTE_PROVIDERS  # noqa: F403
from byron.global_symbols import ATTRIBUTE_SELEMENT as ATTRIBUTE_SELEMENT
from byron.global_symbols import ATTRIBUTE_SHARED as ATTRIBUTE_SHARED
from byron.global_symbols import ATTRIBUTE_SIGNATURE as ATTRIBUTE_SIGNATURE
from byron.global_symbols import BYRON_TAG as BYRON_TAG
from byron.global_symbols import DEFAULT_EXTRA_PARAMETERS as DEFAULT_EXTRA_PARAMETERS
from byron.global_symbols import DEFAULT_OPTIONS as DEFAULT_OPTIONS
from byron.global_symbols import FITNESS_FUNCTION as FITNESS_FUNCTION
from byron.global_symbols import FRAME as FRAME
from byron.global_symbols import GENETIC_OPERATOR as GENETIC_OPERATOR
from byron.global_symbols import LINK as LINK
from byron.global_symbols import LOG_LAPSES as LOG_LAPSES
from byron.global_symbols import LOGGING_DEBUG as LOGGING_DEBUG
from byron.global_symbols import LOGGING_ERROR as LOGGING_ERROR
from byron.global_symbols import LOGGING_INFO as LOGGING_INFO
from byron.global_symbols import LOGGING_WARNING as LOGGING_WARNING
from byron.global_symbols import MACRO as MACRO
from byron.global_symbols import PARANOIA_SYSTEM_ERROR as PARANOIA_SYSTEM_ERROR
from byron.global_symbols import PARANOIA_TYPE_ERROR as PARANOIA_TYPE_ERROR
from byron.global_symbols import PARANOIA_VALUE_ERROR as PARANOIA_VALUE_ERROR
from byron.global_symbols import SE_DIRECTORY as SE_DIRECTORY
from byron.global_symbols import STRIPPED_PARAMETERS as STRIPPED_PARAMETERS
from byron.global_symbols import SYNTAX as SYNTAX
from byron.global_symbols import __author__ as __author__
from byron.global_symbols import __codename__ as __codename__
from byron.global_symbols import __copyright__ as __copyright__
from byron.global_symbols import __date__ as __date__
from byron.global_symbols import __version__ as __version__
from byron.global_symbols import debug_mode as debug_mode
from byron.global_symbols import joblib_available as joblib_available
from byron.global_symbols import main_process as main_process
from byron.global_symbols import matplotlib_available as matplotlib_available
from byron.global_symbols import notebook_mode as notebook_mode
from byron.global_symbols import paranoia_mode as paranoia_mode
from byron.global_symbols import psutil_available as psutil_available
from byron.global_symbols import scipy_available as scipy_available
from byron.global_symbols import test_mode as test_mode
from byron.logging import setup_logger  # noqa: F401
from byron.profiles import current_profile  # noqa: F401
from byron.randy import rrandom  # noqa: F401
from byron.registry import Statistics as Statistics  # noqa: F403
from byron.registry import fitness_function as fitness_function
from byron.registry import genetic_operator as genetic_operator
from byron.registry import get_byron_type as get_byron_type
from byron.show_element import as_forest as as_forest
from byron.show_element import as_lgp as as_lgp
from byron.show_element import as_text as as_text
from byron.show_element import estimate_size as estimate_size
from byron.status import REGISTERED as registered  # noqa: F401
from byron.tools.graph import fasten_subtree_parameters  # noqa: F401
from byron.tools.providers import provide_tags as provide_tags  # noqa: F403
from byron.user_messages.messaging import ByronFriendlyWarning, ByronKnownBugWarning, logger  # noqa: F401

#############################################################################
# Patch names to ease debugging and visualization

# noinspection PyUnresolvedReferences

#############################################################################
# Welcome!


def _machine_description() -> tuple[str, str]:
    """Two lines: the host (processor, cores, memory) and Python on the OS.

    The packages and the files that give less are skipped, never an error:
    psutil if available, else `os` and, on Linux, `/proc`.
    """
    # NOTE[GX]: new, for the welcome (22-dec-2026)
    import os
    import platform
    import re
    import subprocess
    import sysconfig
    from pathlib import Path

    # the processor: platform.processor() is empty or just 'arm' on many systems
    cpu = ''
    try:
        if platform.system() == 'Darwin':
            # NOTE[GX]: UTF-8 whatever the locale (25-dec-2026)
            cpu = subprocess.run(
                ['sysctl', '-n', 'machdep.cpu.brand_string'],
                capture_output=True,
                encoding='utf-8',
                errors='replace',
                timeout=2,
            ).stdout.strip()
        elif platform.system() == 'Linux':
            # NOTE[GX]: UTF-8 whatever the locale (25-dec-2026)
            info = Path('/proc/cpuinfo').read_text(encoding='utf-8')
            cpu = re.search(r'^model name\s*:\s*(.+)$', info, re.M)[1].strip()
    except Exception:
        pass
    # the architecture is the fallback when the name of the processor is unknown
    hardware = [cpu or platform.processor() or platform.machine()]

    # cores and memory
    physical = logical = memory = None
    try:
        import psutil

        physical, logical = psutil.cpu_count(logical=False), psutil.cpu_count(logical=True)
        memory = psutil.virtual_memory().total
    except Exception:
        logical = os.cpu_count()
        try:
            memory = os.sysconf('SC_PAGE_SIZE') * os.sysconf('SC_PHYS_PAGES')
        except Exception:
            try:
                # NOTE[GX]: UTF-8 whatever the locale (25-dec-2026)
                info = Path('/proc/meminfo').read_text(encoding='utf-8')
                memory = int(re.search(r'^MemTotal:\s*(\d+) kB', info, re.M)[1]) * 1024
            except Exception:
                pass
    if logical:
        hardware.append(
            f'{physical} cores ({logical} threads)' if physical and physical != logical else f'{logical} cores'
        )
    if memory:
        hardware[-1] += f' with {memory / 2**30:,.0f} GiB RAM'
    # NOTE[GX]: two lines, the host and the environment, instead of one; a
    # free-threaded build of Python is said to be so (27-dec-2026)
    python = f'Python {platform.python_version()}'
    if sysconfig.get_config_var('Py_GIL_DISABLED'):
        python += ' (free-threaded)'
    return f"Host: {', '.join(hardware)}", f'Env:  {python} on {platform.system()} {platform.release()}'


def _settings_description() -> str:
    """One line on the mode: paranoia, hints and profile.

    A profile picked by 'auto' is marked as guessed. The friendly warnings
    are off with `-O`, since they are issued inside `assert`s, or if a warnings
    filter ignores `ByronFriendlyWarning`.
    """
    # NOTE[GX]: new, for the welcome (27-dec-2026)
    import warnings

    name, _, auto = str(current_profile()).partition(' ')  # e.g., 'debug (auto)'
    guessed = ' (guessed)' if auto else ''
    # the first filter on every message and module of the category wins
    action = next(
        (
            action
            for action, message, category, module, line in warnings.filters
            if message is None and module is None and not line and issubclass(ByronFriendlyWarning, category)
        ),
        'default',
    )
    paranoia = 'Paranoid' if paranoia_mode else 'Not paranoid'
    friendly = 'with' if paranoia_mode and action != 'ignore' else 'without'
    return f'Mode: {paranoia}, {friendly} friendly warnings · {name} profile{guessed}'


def _log_description(symbol: str = '⚠️') -> str:
    """One line on the logging: level, handler and progress bars.

    Parameters
    ----------
    symbol
        The mark of the warning, shown if Byron's handler is not attached to
        the logger 'byron'.
    """
    # NOTE[GX]: new, for the welcome (27-dec-2026)
    from logging import getLevelName

    level = logging.logger.getEffectiveLevel()  # maybe set on the root logger
    handled = logging._handler in logging.logger.handlers
    warning = '' if handled else f' ({symbol} not handled by Byron)'
    bars = 'showing progress bars'
    if level > logging.INFO:
        bars = 'not ' + bars  # the level already says why
    elif logging._no_bars_reason:
        bars = f'not {bars} ({logging._no_bars_reason})'
    return f'Log:  Level {getLevelName(level)}{warning} · {bars}'


def welcome(*, file: TextIO | None = None) -> None:
    """Prints the welcome banner.

    It is printed, not logged: no level hides it, and the handlers of the
    application do not receive it.

    Parameters
    ----------
    file
        The text stream to print on. With None, the default, it is
        `sys.stderr` in a script, and the output of the cell, with the
        portrait of Lord Byron, in a notebook.
    """
    # NOTE[GX]: printed on a stream instead of logged at a level (27-dec-2026)
    import re

    v, d = __version__.rsplit(".", maxsplit=1)
    # the symbol © in the text shown; __copyright__ keeps (c)
    copyright_ = __copyright__.replace('(c)', '©')
    # NOTE[GX]: the mode, the host and the environment, one per line
    # (27-dec-2026)
    # NOTE[GX]: a line on the logging; a stream that cannot encode the symbol,
    # e.g., redirected on Windows, gets '!!' (27-dec-2026)
    from sys import stderr, stdout

    from rich.markup import escape as escape_markup

    try:
        symbol = '⚠️'
        symbol.encode(getattr(file or stderr, 'encoding', None) or 'utf-8')
    except (LookupError, UnicodeEncodeError):
        symbol = '!!'
    details = [_settings_description(), _log_description(symbol), *_machine_description()]
    # NOTE[GX]: the labels are dimmed (27-dec-2026)
    labels = re.compile('^(Mode:|Log:|Host:|Env:)')
    __welcome__ = "\n".join(
        [
            f'[bold]This is Byron v{v} [italic]"{__codename__}"[/italic] ({d} @ {__date__})[/]',
            f"[bold]{copyright_}[/]",
            *(labels.sub(r'[dim]\1[/]', escape_markup(line)) for line in details),
        ]
    ).replace('not handled by Byron', '[u]not[/u] handled by Byron')

    if notebook_mode and file is None:
        # NOTE[GX]: show the portrait of Lord Byron beside the text, as HTML
        # (20-dec-2026)
        from html import escape

        from IPython.display import HTML, display

        from byron._portrait import PORTRAIT_PNG_BASE64

        text = (
            f'<b>This is Byron v{escape(v)} <i>"{escape(__codename__)}"</i> ({escape(d)} @ {escape(__date__)})</b>'
            + f'<br><b>{escape(copyright_)}</b>'
            + ''.join('<br>' + labels.sub(r'<span style="opacity: 0.6">\1</span>', escape(line)) for line in details)
        ).replace('not handled by Byron', '<u>not</u> handled by Byron')
        display(
            HTML(
                '<div style="display: flex; align-items: center; gap: 1em;">'
                + f'<img src="data:image/png;base64,{PORTRAIT_PNG_BASE64}" alt="Lord Byron"'
                + ' style="height: 128px; image-rendering: pixelated; border-radius: 8px;">'
                + f'<div style="font-family: monospace; white-space: pre-wrap;">{text}</div></div>'
            )
        )
    else:
        from rich.console import Console

        stdout.flush()  # keeps the order with what was printed before
        # plain text unless the stream is a terminal; never wrapped, and never
        # sent to the output of a notebook when a stream is given
        console = Console(file=file or stderr, force_jupyter=False, highlight=False, soft_wrap=True)
        console.print(__welcome__)


def _is_bare_import() -> bool:
    """Tells whether a bare `import byron` is loading the package.

    The frame of the statement being executed is the first on the stack whose
    current instruction is an import: it must import 'byron' itself, and then
    store it, unlike `from byron import ...`. It relies on the bytecode of
    CPython: if the frames cannot be read, the import is not bare.

    Returns
    -------
    bool
        True for `import byron` and `import byron as ...` only.
    """
    # NOTE[GX]: new, only a bare 'import byron' shows the welcome (27-dec-2026)
    import dis
    import sys

    try:
        frame = sys._getframe()
    except (AttributeError, ValueError):  # no sys._getframe, or no frame
        return False
    while frame is not None:
        if frame.f_code.co_code[frame.f_lasti] == dis.opmap['IMPORT_NAME']:
            instructions = dis.get_instructions(frame.f_code)
            statement = next(i for i in instructions if i.offset == frame.f_lasti)
            return statement.argval == 'byron' and next(instructions).opname.startswith('STORE_')
        frame = frame.f_back
    return False


#############################################################################
# Warnings

# NOTE[GX]: the warnings on the missing optional packages moved to
# profiles._package_warnings, shown in the profiles 'notebook' and 'debug'
# only (19-dec-2026)

#############################################################################
# Profile

# A plain 'import byron' applies the profile 'auto'; 'from byron.debug import
# byron' and the like apply theirs after it, see byron.profiles
# NOTE[GX]: the logging is set up here, not by the module logging, since its
# warning needs the profiles; a logging already set up is left as it is
# (27-dec-2026)
logging.setup_logger(force=False)
profiles.apply_profile('auto')

#############################################################################
# Automatic welcome

# NOTE[GX]: only a bare 'import byron' shows the welcome, not child processes
# nor pytest (27-dec-2026)
if main_process and not test_mode and _is_bare_import():
    welcome()
