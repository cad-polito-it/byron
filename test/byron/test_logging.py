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

import logging
import warnings
from collections.abc import Iterator

import pytest
from rich.progress import Task

import byron
from byron import logging as byron_logging


class _Recorder(logging.Handler):
    """Keeps the records it receives."""

    def __init__(self) -> None:
        super().__init__()
        self.records: list[logging.LogRecord] = []

    def emit(self, record: logging.LogRecord) -> None:
        self.records.append(record)


@pytest.fixture
def recorder() -> Iterator[_Recorder]:
    """Records the messages of the logger 'byron', at its level of the test."""
    handler = _Recorder()
    level = byron_logging.get_level()
    byron_logging.logger.addHandler(handler)
    yield handler
    byron_logging.logger.removeHandler(handler)
    byron_logging.set_level(level)


@pytest.fixture(autouse=True)
def no_bars() -> Iterator[None]:
    """Starts and ends each test without progress bars, at level INFO."""
    level = byron_logging.get_level()
    byron_logging.set_level(byron_logging.INFO)
    byron_logging.reset()
    yield
    byron_logging.reset()
    byron_logging.set_level(level)


def _task(bar: byron_logging.ProgressBar) -> Task:
    """Returns the Rich task that shows `bar`."""
    assert byron_logging._progress is not None
    return next(t for t in byron_logging._progress.tasks if t.id == bar.task_id)


def test_exported() -> None:
    assert byron.logging is byron_logging
    assert byron_logging.logger is byron.logger
    assert byron_logging.INFO == logging.INFO


def test_from_import(recorder: _Recorder) -> None:
    """`from byron import logging` gives the functions of the standard one."""
    byron_logging.set_level(byron_logging.INFO)
    byron_logging.info("hello %s", 'world')
    assert [r.getMessage() for r in recorder.records] == ["hello world"]


def test_set_level(recorder: _Recorder) -> None:
    byron_logging.set_level(byron_logging.WARNING)
    assert byron_logging.get_level() == logging.WARNING
    assert not byron_logging.is_enabled_for(byron_logging.INFO)
    byron_logging.set_level('info')
    assert byron_logging.get_level() == logging.INFO
    byron_logging.set_level('DEBUG')
    assert byron_logging.is_enabled_for(byron_logging.DEBUG)


def test_new_bar_is_hidden_until_set() -> None:
    """The task shows its values at once, not Rich's default total of 100."""
    seen = list()
    progress_class = byron_logging.Progress

    class Spy(progress_class):
        def update(self, task_id, **kwargs):
            if kwargs.get('visible'):
                task = next(t for t in self.tasks if t.id == task_id)
                seen.append((task.visible, task.total, task.completed))
            return super().update(task_id, **kwargs)

    byron_logging.Progress = Spy
    try:
        byron_logging.start_progress("Determinate", total=40, completed=3)
        byron_logging.start_progress("Pulsing")
    finally:
        byron_logging.Progress = progress_class
    assert seen == [(False, 40, 3), (False, None, 0)]


def test_messages(recorder: _Recorder) -> None:
    byron_logging.set_level(byron_logging.INFO)
    byron_logging.debug("dropped")
    byron_logging.info("info %d", 1)
    byron_logging.warning("warning %s", 'two')
    byron_logging.error("error")
    byron_logging.critical("critical")
    byron_logging.log(byron_logging.WARNING, "log")
    try:
        raise ValueError("boom")
    except ValueError:
        byron_logging.exception("exception")
    messages = [(r.levelno, r.getMessage()) for r in recorder.records]
    assert messages == [
        (logging.INFO, "info 1"),
        (logging.WARNING, "warning two"),
        (logging.ERROR, "error"),
        (logging.CRITICAL, "critical"),
        (logging.WARNING, "log"),
        (logging.ERROR, "exception"),
    ]
    assert recorder.records[-1].exc_info is not None
    # the records point to the caller, not to byron.logging
    assert {r.funcName for r in recorder.records} == {'test_messages'}


def test_progress_keeps_last_values() -> None:
    bar = byron_logging.start_progress("bar", total=100)
    byron_logging.progress(completed=10)
    assert (_task(bar).completed, _task(bar).total) == (10, 100)
    byron_logging.progress(total=50)
    assert (_task(bar).completed, _task(bar).total) == (10, 50)
    byron_logging.progress(20, 80)
    assert (_task(bar).completed, _task(bar).total) == (20, 80)


@pytest.mark.parametrize('total', [None, 0, 0.0, 5])
def test_progress_without_usable_total(total: float | None) -> None:
    bar = byron_logging.start_progress("bar", total=total, completed=10)
    assert not bar.is_determinate
    assert _task(bar).total is None
    assert _task(bar).completed == 10


def test_progress_switches_display() -> None:
    bar = byron_logging.start_progress("bar", total=10)
    byron_logging.progress(completed=11)
    assert _task(bar).total is None
    byron_logging.progress(total=20)
    assert bar.is_determinate
    assert (_task(bar).completed, _task(bar).total) == (11, 20)


def test_nested_progress() -> None:
    outer = byron_logging.start_progress("outer", total=3)
    inner = byron_logging.start_progress("inner", total=10)
    assert _task(inner).description == "  inner"
    byron_logging.progress(completed=5)  # the innermost bar
    assert (_task(outer).completed, _task(inner).completed) == (0, 5)
    byron_logging.stop_progress()
    assert byron_logging._bars == [outer]
    byron_logging.progress(completed=1)
    assert _task(outer).completed == 1
    assert [t.id for t in byron_logging._progress.tasks] == [outer.task_id]
    byron_logging.stop_progress()
    assert byron_logging._progress is None


def test_context_manager_stops_nested_bars() -> None:
    with byron_logging.start_progress("outer") as outer:
        byron_logging.start_progress("left open")
        byron_logging.start_progress("left open too")
        with byron_logging.start_progress("inner"):
            assert len(byron_logging._bars) == 4
        assert len(byron_logging._bars) == 3
    assert byron_logging._bars == []
    assert byron_logging._progress is None
    byron_logging.stop_progress(outer)  # already stopped: nothing happens


def test_reset() -> None:
    byron_logging.start_progress("outer")
    byron_logging.start_progress("inner")
    byron_logging.reset()
    assert byron_logging._bars == []
    assert byron_logging._progress is None
    byron_logging.progress(completed=1)  # no bar: nothing happens
    byron_logging.stop_progress()  # no bar: nothing happens
    bar = byron_logging.start_progress("again", total=2)
    assert _task(bar).description == "again"


def test_hidden_progress(recorder: _Recorder) -> None:
    byron_logging.set_level(byron_logging.WARNING)
    outer = byron_logging.start_progress("outer")  # INFO: hidden
    assert not outer.is_shown
    assert byron_logging._progress is None
    byron_logging.progress(completed=3, total=10)  # works on the hidden bar
    assert (outer.completed, outer.total) == (3, 10)
    inner = byron_logging.start_progress("inner", level=byron_logging.WARNING)
    assert inner.is_shown
    assert _task(inner).description == "inner"  # not indented by hidden bars
    byron_logging.start_progress("innermost", level=byron_logging.DEBUG)
    assert [b.is_shown for b in byron_logging._bars] == [False, True, False]
    byron_logging.stop_progress()
    byron_logging.stop_progress()
    assert byron_logging._progress is None  # no bar shown: display stopped
    assert byron_logging._bars == [outer]
    byron_logging.stop_progress()
    assert byron_logging._bars == []


def test_progress_level_default(recorder: _Recorder) -> None:
    byron_logging.set_level(byron_logging.INFO)
    assert byron_logging.start_progress("info").is_shown
    assert not byron_logging.start_progress("debug", level=byron_logging.DEBUG).is_shown


def test_progress_refreshes_on_every_change() -> None:
    """No refresh thread: the display is redrawn when a bar changes."""
    refreshes = list()
    progress_class = byron_logging.Progress

    class Spy(progress_class):
        def refresh(self) -> None:
            refreshes.append(len(self.tasks))
            super().refresh()

    byron_logging.Progress = Spy
    try:
        with byron_logging.start_progress("Outer", total=2, level=byron_logging.CRITICAL):
            assert not byron_logging._progress.live.auto_refresh
            before = len(refreshes)
            byron_logging.progress(completed=1)
            byron_logging.progress(total=4)
            assert len(refreshes) == before + 2
    finally:
        byron_logging.Progress = progress_class
        byron_logging.reset()


def test_warnings_go_through_the_logger(monkeypatch: pytest.MonkeyPatch) -> None:
    """Warnings are logged on 'py.warnings', through the handler of Byron."""
    assert byron_logging._warnings_logger.handlers == byron_logging.logger.handlers  # one console
    records = list()
    monkeypatch.setattr(byron_logging._warnings_logger, 'handlers', [_ListHandler(records)])
    with warnings.catch_warnings():
        warnings.simplefilter('always')
        warnings.showwarning = byron_logging._show_warning  # catch_warnings restores it
        warnings.warn("a [bracketed] warning", UserWarning)
    assert [(r.levelno, r.getMessage().split(' ┈ ')[0]) for r in records] == [
        (logging.WARNING, "UserWarning: a [bracketed] warning")
    ]
    assert records[0].markup is False


class _ListHandler(logging.Handler):
    """Keeps the records it handles."""

    def __init__(self, records: list) -> None:
        super().__init__()
        self.records = records

    def emit(self, record: logging.LogRecord) -> None:
        self.records.append(record)
