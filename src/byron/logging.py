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
# v1 / December 2026 / Claude Code (CC)

"""Logging and progress bars of Byron, built on Rich.

Exported as `byron.logging`, it mimics the standard module `logging` on the
logger 'byron': `debug`, `info`, `warning`, `error`, `critical`, `exception`
and `log` write a message, `set_level` and `get_level` handle the threshold;
`hesitant_log` drops a message that comes too soon after the previous one.

`setup_logger` sets up the logging of Byron: a handler on the logger
'byron'. `import byron` calls it only if the application has not set up
logging yet, i.e., if neither the root logger nor 'byron' has a handler;
otherwise, Byron's messages go to the handlers of the application. Calling it
again does no harm. Python warnings do not go through the logging: Python
shows them as usual.

`start_progress` shows a progress bar, `progress` updates it, `stop_progress`
removes it, and the bar disappears. While a bar is shown, the messages, and
anything printed, scroll above it. In a notebook, the bars are not drawn: their state is logged when
they start and stop, and when they move by 10% or after 60 seconds.

The messages and the progress bars share one Rich console, in a terminal and
in a notebook alike; the Python warnings, written by Python on stderr, still
scroll above the bars, since the bars redirect stdout and stderr. In a
terminal, the console follows the width of the terminal; in a notebook, which
has no width that the kernel can read, the width is read again at every
output from the variable `JUPYTER_COLUMNS`, or `COLUMNS`, or is the width set
by `set_notebook_width`, 115 by default.

A bar started while another one is shown is nested inside it, so a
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
    'set_notebook_width',
    'setup_logger',
    'start_progress',
    'stop_progress',
    'warning',
]

import logging
import os
import time
from datetime import timedelta
from types import TracebackType
from typing import Any, Self

from rich.console import Console, ConsoleDimensions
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

from byron.global_symbols import LOG_LAPSES, PARANOIA_SYSTEM_ERROR, PARANOIA_VALUE_ERROR, notebook_mode, test_mode

DEBUG = logging.DEBUG
INFO = logging.INFO
WARNING = logging.WARNING
ERROR = logging.ERROR
CRITICAL = logging.CRITICAL

# The logger messages and the progress bars share one console:
# Rich prints the messages above the bars only if they go through the same
# console


# The width in a notebook when the environment gives none, see
# set_notebook_width
_notebook_default_width = 115


def _notebook_width() -> int:
    """The width of the console in a notebook, read from the environment."""
    # NOTE[CC]: the fallback is set by set_notebook_width, e.g., by the profile
    # 'notebook', instead of a fixed 115 (19-dec-2026)
    return int(os.environ.get('JUPYTER_COLUMNS') or os.environ.get('COLUMNS') or _notebook_default_width)


def set_notebook_width(columns: int) -> None:
    """Sets the width of the output in a notebook when none is given.

    The variables `JUPYTER_COLUMNS` and `COLUMNS`, if set, still win. The
    width takes effect at the next output; it has no effect in a terminal.

    Parameters
    ----------
    columns
        The number of columns, at least 1.
    """
    global _notebook_default_width
    assert columns >= 1, f"{PARANOIA_VALUE_ERROR}: invalid width {columns}: expected at least 1 column"
    _notebook_default_width = columns


class _NotebookConsole(Console):
    """A console whose width is read again at every output.

    A notebook has no width that the kernel can read, and Rich would fall
    back to 80 columns; the width is `JUPYTER_COLUMNS`, or `COLUMNS`, or 115
    as in Rich's own notebook output, read when the console writes, so that
    changing the variable takes effect at once.
    """

    @property
    def size(self) -> ConsoleDimensions:
        return ConsoleDimensions(_notebook_width(), super().size.height)

    @size.setter
    def size(self, new_size: tuple[int, int]) -> None:
        Console.size.fset(self, new_size)


if notebook_mode:
    # NOTE[CC]: in a notebook, Rich showed each message as a separate HTML
    # output, with blank space around it; the bars are not drawn there, so
    # the console writes text with ANSI colors on sys.stdout, which Jupyter
    # joins in one output (17-dec-2026)
    # NOTE[CC]: the width is read at every output, not once (18-dec-2026)
    _console = _NotebookConsole(force_jupyter=False, force_terminal=True, color_system='256')
else:
    # NOTE[CC]: the width was fixed at 120 columns in debug mode, i.e.,
    # without -O; Rich now takes the width of the terminal, at every output
    # (17-dec-2026)
    _console = Console()

logger = logging.getLogger('byron')

# The real `Logger.setLevel`, which `logger.setLevel` no longer is (see
# `_deprecated_set_level`): Byron sets the threshold through it
_set_threshold = logging.Logger.setLevel

# The level that Byron set last on 'byron', in setup_logger or with a profile;
# None if Byron never set it, i.e., the application did
_own_level: int | None = None

# Alternative symbols: ⍄ ┊
# NOTE[CC]: a RichHandler on the shared console in notebooks too, so that
# messages look the same; it renders the markup of Byron (17-dec-2026)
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


def _default_level() -> int:
    """The level of the logger 'byron' when Byron sets it up.

    It is the level of the profile that 'auto' picks (see `byron.profiles`),
    WARNING under pytest.
    """
    if test_mode:
        return WARNING
    if notebook_mode:
        return INFO
    # NOTE[CC]: the levels of the profiles 'debug' and 'production'; it was
    # DEBUG with the paranoia checks, INFO without (19-dec-2026)
    return INFO if __debug__ else WARNING


#############################################################################
# Setup


def setup_logger() -> None:
    """Sets up the logging of Byron.

    The logger 'byron' gets Byron's handler, which writes on the console of
    the progress bars, and stops propagating to the root logger; its level
    is set only if it has none, to the level of the profile that 'auto'
    picks: INFO in a notebook, INFO in paranoia mode, WARNING otherwise, and
    WARNING under pytest. Nothing else is touched: the root logger, the
    other loggers of the application and the Python warnings keep their
    configuration.

    `import byron` calls it only if the application has not set up logging
    yet; an application that has may call it to use Byron's console anyway.
    It is idempotent: calling it again adds no handler, and keeps a level set
    in the meantime, e.g., with `set_level`.
    """
    if _handler not in logger.handlers:
        logger.addHandler(_handler)
    logger.propagate = False
    global _own_level
    if logger.level == logging.NOTSET:
        _own_level = _default_level()
        _set_threshold(logger, _own_level)
    # NOTE[CC]: the Python warnings are no longer captured on the logger
    # 'py.warnings' (logging.captureWarnings): Python shows them as usual
    # (19-dec-2026)


def _set_own_level(level: int) -> None:
    """Sets the level of the logger 'byron', unless the application did.

    The level belongs to Byron only while it is the one that Byron set last,
    in `setup_logger` or here: an application that set up logging, or set
    the level of 'byron' before or after the import, keeps its level.

    Parameters
    ----------
    level
        The new level, such as `byron.logging.INFO`.
    """
    global _own_level
    if _own_level is None or logger.level != _own_level:
        return
    _own_level = level
    _set_threshold(logger, level)


def _logging_is_set_up() -> bool:
    """Tells whether the application has already set up logging.

    It has if the root logger or the logger 'byron' has a handler.
    """
    return any(logging.getLogger(name).handlers for name in ('', 'byron'))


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
    _set_threshold(logger, level.upper() if isinstance(level, str) else level)


def _deprecated_set_level(level: int | str) -> None:
    """Replaces `logger.setLevel`: warns, then calls `set_level`."""
    # NOTE[CC]: `byron.logger.setLevel` is deprecated in favor of `set_level`;
    # a lazy import, as `user_messages` imports this module (24-dec-2026)
    from byron.user_messages import deprecation_warning

    deprecation_warning("'byron.logger.setLevel' is deprecated: expected 'byron.logging.set_level' — same arguments")
    set_level(level)


# An instance attribute shadows the method: the logger stays a plain
# `logging.Logger`
setattr(logger, 'setLevel', _deprecated_set_level)


def get_level() -> int:
    """Returns the threshold of the logger."""
    return logger.level


def is_enabled_for(level: int) -> bool:
    """Checks whether a message at `level` would be shown."""
    return logger.isEnabledFor(level)


def log(level: int | str, message: str, *args: object, **kwargs: Any) -> None:
    """Logs `message % args` at `level`, a number or a name such as 'info'."""
    # NOTE[CC]: the level may be a name, as in `set_level` (22-dec-2026)
    if isinstance(level, str):
        level = logging.getLevelNamesMapping()[level.upper()]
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
    description
        The text that names the bar.
    total
        The last total set, possibly None or 0.
    completed
        The last amount completed set.
    level
        The verbosity of the bar, and the level of its messages in a
        notebook.
    task_id
        The Rich task that draws the bar, None if the bar is hidden or in a
        notebook.
    start_time
        When the bar started, as `time.monotonic`.
    logged_time
        When the state of the bar was last logged, in a notebook.
    logged_completed
        The amount completed last logged, in a notebook.
    """

    def __init__(self, description: str, total: float | None, completed: float, level: int) -> None:
        self.description = description
        self.total = total
        self.completed = completed
        self.level = level
        self.task_id: TaskID | None = None
        self._shown = False
        self.start_time = time.monotonic()
        self.logged_time = self.start_time
        self.logged_completed = completed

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
        """Checks whether the bar is shown, i.e., drawn or logged."""
        return self._shown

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

# in a notebook, the state of a bar is logged again after this many seconds,
# or after this fraction of its total
_LOG_LAPSE = 60
_LOG_STEP = 0.1


def _log_progress(bar: ProgressBar, event: str = '') -> None:
    """Logs the state of `bar`, which is not drawn in a notebook.

    Parameters
    ----------
    bar
        The bar, shown.
    event
        The word before the state, such as 'started'; none for an update.
    """
    now = time.monotonic()
    state = _format_number(bar.completed)
    if bar.is_determinate:
        assert bar.total, f"{PARANOIA_SYSTEM_ERROR}: a determinate bar has no total"
        state += f"/{_format_number(bar.total)} ({bar.completed / bar.total:.0%})"
    logger.log(
        bar.level,
        "%s: %s%s ┈ %s",
        bar.description,
        f"{event} " if event else '',
        state,
        timedelta(seconds=int(now - bar.start_time)),
        extra={'markup': False},  # a description may hold [brackets]
    )
    bar.logged_time = now
    bar.logged_completed = bar.completed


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

    In a notebook, the bar is not drawn: its state is logged at `level`
    when it starts and when it stops, and by `progress` after 10% of the
    total or 60 seconds since the last message.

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
    bar = ProgressBar(description, total, completed, level)
    _bars.append(bar)
    if not logger.isEnabledFor(level):
        return bar
    bar._shown = True
    if notebook_mode:
        # NOTE[CC]: in a notebook, the state of a bar is logged instead of
        # drawn (17-dec-2026)
        _log_progress(bar, "started")
        return bar
    if _progress is None:
        # a new display for each run: a stopped one cannot be reused
        # NOTE[CC]: only in a terminal, since the bars are not drawn in a
        # notebook: the bar fills the width of the terminal, and a refresh
        # thread follows its resizing and animates the spinner and the time;
        # _update_display still redraws the bars when they change
        # (17-dec-2026)
        # NOTE[CC]: transient, the bars disappear when the display stops, so
        # that the messages logged after a run are not printed below a stale
        # bar (21-dec-2026)
        _progress = Progress(
            SpinnerColumn(),
            TextColumn('{task.description}'),
            BarColumn(bar_width=None),
            _CountColumn(),
            TaskProgressColumn(),
            TimeElapsedColumn(),
            console=_console,
            refresh_per_second=4,
            expand=True,
            transient=True,
        )
        _progress.start()
    indent = '  ' * sum(b.is_shown for b in _bars[:-1])  # without the new one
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

    In a notebook, the state of a bar shown is logged instead, if it moved
    by 10% of the total or more, or after 60 seconds, since the last
    message.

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
    if not notebook_mode:
        _update_display(bar)
    elif bar.is_shown and (
        time.monotonic() - bar.logged_time >= _LOG_LAPSE
        or (
            bar.total is not None
            and bar.is_determinate
            and abs(bar.completed - bar.logged_completed) >= _LOG_STEP * bar.total
        )
    ):
        _log_progress(bar)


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

    The bars disappear from the screen, since the display is transient: the
    messages logged afterwards follow the last ones. Nothing happens without
    bars, or if `bar` was already stopped. In a notebook, the last state of
    each bar shown is logged instead, the innermost first.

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
        if notebook_mode and b.is_shown:
            _log_progress(b, "ended")
        if b.task_id is not None and any(o.is_shown for o in _bars):
            assert _progress is not None, f"{PARANOIA_SYSTEM_ERROR}: a progress bar is shown, but there is no display"
            _progress.remove_task(b.task_id)
            _progress.refresh()  # without it, the bar lingers until the next tick
    if _progress is not None and not any(o.is_shown for o in _bars):
        _progress.stop()
        _progress = None


def reset() -> None:
    """Removes all the progress bars and their display.

    Use it to clean up after a run that was interrupted before stopping its
    bars, e.g., by an exception or by the user.
    """
    global _progress
    _bars.clear()
    if _progress is not None:
        _progress.stop()
        _progress = None


#############################################################################
# Automatic setup, when the package is imported

if not _logging_is_set_up():
    setup_logger()
