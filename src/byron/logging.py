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
# v1 / December 2026 / Claude Code (CC)

"""Logging and progress bars of Byron, built on Rich.

Exported as `byron.logging`, it mimics the standard module `logging` on the
logger 'byron': `debug`, `info`, `warning`, `error`, `critical`, `exception`
and `log` write a message, `set_level` and `get_level` handle the threshold;
`hesitant_log` drops a message that comes too soon after the previous one.

`start_progress` shows a progress bar, `progress` updates it, `stop_progress`
removes it. While a bar is shown, the messages, and anything printed, scroll
above it. The bars are redrawn only when they change, never by a background
thread, which misbehaves in notebooks.

The messages, the progress bars and the Python warnings share one Rich
console, in a terminal and in a notebook alike: warnings are logged on the
logger 'py.warnings', as `logging.captureWarnings` would do, through the
same handler. A bar started while another one is shown is nested inside it, so a
function can show its own bar without knowing whether its caller shows one:
`progress` and `stop_progress` always work on the innermost bar. `reset`
removes all the bars, e.g., after an interrupted run.

Examples
--------
>>> from byron import logging as byron_logging
>>> byron_logging.set_level(byron_logging.INFO)
>>> with byron_logging.start_progress("Generations", total=100):
...     for generation in range(100):
...         byron_logging.start_progress("Evaluation", total=50)
...         for individual in range(50):
...             byron_logging.progress(completed=individual + 1)
...         byron_logging.stop_progress()
...         byron_logging.info("Generation %d done", generation)
...         byron_logging.progress(completed=generation + 1)
"""

__all__ = [
    'CRITICAL',
    'DEBUG',
    'ERROR',
    'INFO',
    'WARNING',
    'ProgressBar',
    'critical',
    'debug',
    'error',
    'exception',
    'get_level',
    'hesitant_log',
    'info',
    'is_enabled_for',
    'log',
    'logger',
    'progress',
    'reset',
    'set_level',
    'start_progress',
    'stop_progress',
    'warning',
]

import logging
import time
import warnings
from pathlib import Path
from types import TracebackType
from typing import Any, Self, TextIO

from rich.console import Console
from rich.highlighter import NullHighlighter
from rich.logging import RichHandler
from rich.progress import (
    BarColumn,
    Progress,
    ProgressColumn,
    SpinnerColumn,
    Task,
    TaskID,
    TaskProgressColumn,
    TextColumn,
    TimeElapsedColumn,
)
from rich.text import Text

from byron.global_symbols import LOG_LAPSES, PARANOIA_SYSTEM_ERROR, debug_mode, notebook_mode, test_mode

DEBUG = logging.DEBUG
INFO = logging.INFO
WARNING = logging.WARNING
ERROR = logging.ERROR
CRITICAL = logging.CRITICAL

# The logger messages, the warnings and the progress bars share one console:
# Rich prints the messages above the bars only if they go through the same
# console, in a terminal and in a notebook alike
_console = Console(width=120) if debug_mode and not notebook_mode else Console()

logging.basicConfig()  # initialize logging
logger = logging.getLogger('byron')
logger.propagate = False

# Alternative symbols: ⍄ ┊
# NOTE[CC]: a RichHandler on the shared console in notebooks too; a plain
# StreamHandler there wrote around the progress bars (17-dec-2026)
_handler = RichHandler(
    console=_console,
    log_time_format='%H:%M:%S',  # '%H:%M:%S.%f'
    omit_repeated_times=False,
    show_path=False,
    markup=True,
    highlighter=NullHighlighter(),
    keywords=['▷'],
)
_handler.setFormatter(logging.Formatter('▷ %(message)s'))
logger.handlers = [_handler]

if test_mode:
    logger.setLevel(WARNING)
elif notebook_mode:
    logger.setLevel(INFO)
elif __debug__:
    logger.setLevel(DEBUG)
else:
    logger.setLevel(INFO)

#############################################################################
# Warnings

# the logger of logging.captureWarnings, on the shared console
_warnings_logger = logging.getLogger('py.warnings')
_warnings_logger.handlers = [_handler]
_warnings_logger.propagate = False
_python_showwarning = warnings.showwarning


def _show_warning(
    message: Warning | str,
    category: type[Warning],
    filename: str,
    lineno: int,
    file: TextIO | None = None,
    line: str | None = None,
) -> None:
    """Logs a warning on 'py.warnings', instead of printing it.

    It replaces `warnings.showwarning`, so the filters of `warnings` still
    decide which warnings are shown, and `warnings.catch_warnings` still
    records them. A warning written to an explicit file is left to Python.
    """
    # NOTE[CC]: warnings were printed on stderr, around the bars (17-dec-2026)
    if file is not None:
        _python_showwarning(message, category, filename, lineno, file, line)
        return
    _warnings_logger.warning(
        "%s: %s ┈ %s:%d",
        category.__name__,
        str(message).strip(),
        Path(filename).name,
        lineno,
        extra={'markup': False},  # a message may hold [brackets]
    )


warnings.showwarning = _show_warning  # ty: ignore[invalid-assignment]  # same signature, as documented

#############################################################################
# Messages


def set_level(level: int | str) -> None:
    """Sets the threshold of the logger: messages below `level` are dropped.

    Parameters
    ----------
    level
        A level, such as `byron.logging.INFO`, or its name, in any case,
        such as 'info'.
    """
    logger.setLevel(level.upper() if isinstance(level, str) else level)


def get_level() -> int:
    """Returns the threshold of the logger."""
    return logger.level


def is_enabled_for(level: int) -> bool:
    """Checks whether a message at `level` would be shown."""
    return logger.isEnabledFor(level)


def log(level: int, message: str, *args: object, **kwargs: Any) -> None:
    """Logs `message % args` at `level`, as `logging.Logger.log`."""
    kwargs.setdefault('stacklevel', 2)  # report the caller, not this function
    logger.log(level, message, *args, **kwargs)


def debug(message: str, *args: object, **kwargs: Any) -> None:
    """Logs `message % args` at level DEBUG."""
    kwargs.setdefault('stacklevel', 2)
    logger.debug(message, *args, **kwargs)


def info(message: str, *args: object, **kwargs: Any) -> None:
    """Logs `message % args` at level INFO."""
    kwargs.setdefault('stacklevel', 2)
    logger.info(message, *args, **kwargs)


def warning(message: str, *args: object, **kwargs: Any) -> None:
    """Logs `message % args` at level WARNING."""
    kwargs.setdefault('stacklevel', 2)
    logger.warning(message, *args, **kwargs)


def error(message: str, *args: object, **kwargs: Any) -> None:
    """Logs `message % args` at level ERROR."""
    kwargs.setdefault('stacklevel', 2)
    logger.error(message, *args, **kwargs)


def critical(message: str, *args: object, **kwargs: Any) -> None:
    """Logs `message % args` at level CRITICAL."""
    kwargs.setdefault('stacklevel', 2)
    logger.critical(message, *args, **kwargs)


def exception(message: str, *args: object, **kwargs: Any) -> None:
    """Logs `message % args` at level ERROR, with the current exception."""
    kwargs.setdefault('stacklevel', 2)
    logger.exception(message, *args, **kwargs)


def hesitant_log(lapse: float, level: int, message: str, *args: object, **kwargs: Any) -> None:
    """Logs `message % args` at `level`, unless it comes too soon.

    The message is dropped if another one was logged this way at the same
    level less than `lapse` seconds before.
    """
    # NOTE[CC]: moved from user_messages/messaging.py, where it is still
    # installed as logger.hesitant_log (16-dec-2026)
    now = time.time()
    if now - LOG_LAPSES[level] >= lapse:
        kwargs.setdefault('stacklevel', 2)
        logger.log(level, message, *args, **kwargs)
        LOG_LAPSES[level] = now


#############################################################################
# Progress bars


class ProgressBar:
    """A progress bar started by `start_progress`.

    It is also a context manager: leaving the `with` block stops the bar,
    together with the bars nested in it that are still running.

    Attributes
    ----------
    task_id
        The Rich task that shows the bar, None if the bar is hidden.
    total
        The last total set, possibly None or 0.
    completed
        The last amount completed set.
    """

    def __init__(self, task_id: TaskID | None, total: float | None, completed: float) -> None:
        self.task_id = task_id
        self.total = total
        self.completed = completed

    def __enter__(self) -> Self:
        return self

    def __exit__(
        self,
        exc_type: type[BaseException] | None,
        exc_value: BaseException | None,
        traceback: TracebackType | None,
    ) -> None:
        stop_progress(self)

    @property
    def is_shown(self) -> bool:
        """Checks whether the bar is on the screen, i.e., not hidden."""
        return self.task_id is not None

    @property
    def is_determinate(self) -> bool:
        """Checks whether the bar can show a percentage of the total."""
        return bool(self.total) and self.completed <= self.total


class _CountColumn(ProgressColumn):
    """Shows 'completed/total', or only 'completed' without a usable total."""

    def render(self, task: Task) -> Text:
        count = _format_number(task.completed)
        if task.total is not None:
            count += f"/{_format_number(task.total)}"
        return Text(count, style='progress.download')


def _format_number(number: float) -> str:
    """Formats an amount, without decimals when it is an integer."""
    return f"{number:.0f}" if float(number).is_integer() else f"{number:.2f}"


_progress: Progress | None = None  # the Rich display, while a bar is shown
_bars: list[ProgressBar] = []  # the bars shown, the innermost last


def start_progress(
    description: str = '', total: float | None = None, completed: float = 0, level: int = INFO
) -> ProgressBar:
    """Starts a new progress bar, nested in the innermost one if any.

    `progress` and `stop_progress` then work on the new bar, until it is
    stopped. Without a usable total (None or 0, or less than `completed`),
    the bar pulses and shows only the amount completed.

    The bar is shown only if a message at `level` would be, when it starts;
    a hidden bar still takes `progress` and `stop_progress`, so the caller
    does not need to know. A bar nested in hidden ones is indented only by
    the bars shown.

    Parameters
    ----------
    description
        The text on the left of the bar.
    total
        The amount that completes the bar.
    completed
        The amount already completed.
    level
        The verbosity of the bar, as the level of a message.

    Returns
    -------
    ProgressBar
        The new bar, also usable as a context manager that stops it.
    """
    global _progress
    bar = ProgressBar(None, total, completed)
    _bars.append(bar)
    if not logger.isEnabledFor(level):
        return bar
    if _progress is None:
        # a new display for each run: a stopped one cannot be reused in Jupyter
        # NOTE[CC]: no refresh thread, which misbehaves in notebooks;
        # _update_display redraws the bars when they change (17-dec-2026)
        _progress = Progress(
            SpinnerColumn(),
            TextColumn('{task.description}'),
            BarColumn(),
            _CountColumn(),
            TaskProgressColumn(),
            TimeElapsedColumn(),
            console=_console,
            auto_refresh=False,
        )
        _progress.start()
    indent = '  ' * sum(b.is_shown for b in _bars)  # the new one is not, yet
    # NOTE[CC]: fix, Rich's default total (100) showed for a frame; the task
    # stays hidden until its values are set (16-dec-2026)
    bar.task_id = _progress.add_task(indent + description, visible=False)
    _update_display(bar)
    _progress.update(bar.task_id, visible=True)
    _progress.refresh()
    return bar


def progress(completed: float | None = None, total: float | None = None) -> None:
    """Updates the innermost progress bar; does nothing without bars.

    A missing argument keeps its last value, so `progress(completed=10)`
    changes only the amount completed, and `progress(total=100)` only the
    total. Without a usable total (None or 0, or less than `completed`),
    the bar pulses and shows only the amount completed.

    Parameters
    ----------
    completed
        The amount completed.
    total
        The amount that completes the bar.
    """
    if not _bars:
        return
    bar = _bars[-1]
    if completed is not None:
        bar.completed = completed
    if total is not None:
        bar.total = total
    _update_display(bar)


def _update_display(bar: ProgressBar) -> None:
    """Shows the total and the amount completed of `bar`, if it is shown.

    The display is redrawn at once: there is no automatic refresh.
    """
    if bar.task_id is None:
        return
    assert _progress is not None, f"{PARANOIA_SYSTEM_ERROR}: a progress bar is shown, but there is no display"
    if bar.is_determinate:
        _progress.update(bar.task_id, completed=bar.completed, total=bar.total)
    else:
        _progress.update(bar.task_id, completed=bar.completed)
        # update() takes a total of None as "unchanged": clear it directly,
        # so that the bar pulses
        task = next(t for t in _progress.tasks if t.id == bar.task_id)
        task.total = None
    _progress.refresh()


def stop_progress(bar: ProgressBar | None = None) -> None:
    """Removes the innermost progress bar, or `bar` and the bars nested in it.

    The outermost bar shown stays on the screen in its last state, the
    nested ones disappear. Nothing happens without bars, or if `bar` was
    already stopped.

    Parameters
    ----------
    bar
        The bar to stop, as returned by `start_progress`; by default the
        innermost one.
    """
    global _progress
    if bar is None:
        stopped = _bars[-1:]
    elif bar in _bars:
        stopped = _bars[_bars.index(bar) :]
    else:
        return
    for b in reversed(stopped):
        _bars.remove(b)
        if b.task_id is not None and any(o.is_shown for o in _bars):
            assert _progress is not None, f"{PARANOIA_SYSTEM_ERROR}: a progress bar is shown, but there is no display"
            _progress.remove_task(b.task_id)
            _progress.refresh()  # without it, the bar lingers until the next tick
    if _progress is not None and not any(o.is_shown for o in _bars):
        _progress.stop()
        _progress = None


def reset() -> None:
    """Removes all the progress bars, leaving them on the screen as they are.

    Use it to clean up after a run that was interrupted before stopping its
    bars, e.g., by an exception or by the user.
    """
    global _progress
    _bars.clear()
    if _progress is not None:
        _progress.stop()
        _progress = None
