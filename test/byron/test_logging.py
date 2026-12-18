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
import subprocess
import sys
import textwrap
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
    assert byron.setup_logger is byron_logging.setup_logger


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
    """The display is redrawn at once when a bar changes."""
    refreshes = list()
    progress_class = byron_logging.Progress

    class Spy(progress_class):
        def refresh(self) -> None:
            refreshes.append(len(self.tasks))
            super().refresh()

    byron_logging.Progress = Spy
    try:
        with byron_logging.start_progress("Outer", total=2, level=byron_logging.CRITICAL):
            before = len(refreshes)
            byron_logging.progress(completed=1)
            byron_logging.progress(total=4)
            assert len(refreshes) == before + 2
    finally:
        byron_logging.Progress = progress_class
        byron_logging.reset()


def test_warnings_go_through_the_logger(monkeypatch: pytest.MonkeyPatch) -> None:
    """Warnings are logged on 'py.warnings', on the console of Byron."""
    handler = byron_logging._warnings_handler
    assert handler in byron_logging._warnings_logger.handlers
    assert handler.console is byron_logging._handler.console  # one console
    assert not handler.markup  # a warning may hold [brackets]
    records = list()
    recorder = _ListHandler(records)
    recorder.addFilter(byron_logging._strip_warning)
    monkeypatch.setattr(byron_logging._warnings_logger, 'handlers', [recorder])
    with warnings.catch_warnings():
        warnings.simplefilter('always')
        # pytest records the warnings of a test by replacing showwarning:
        # put back the function of captureWarnings, which catch_warnings
        # then restores
        warnings.showwarning = logging._showwarning  # ty: ignore[unresolved-attribute]
        warnings.warn("\n  a [bracketed] warning", UserWarning)
    assert [r.levelno for r in records] == [logging.WARNING]
    message = records[0].getMessage()
    assert message == message.strip()
    assert "UserWarning:" in message and "a [bracketed] warning" in message


class _ListHandler(logging.Handler):
    """Keeps the records it handles."""

    def __init__(self, records: list) -> None:
        super().__init__()
        self.records = records

    def emit(self, record: logging.LogRecord) -> None:
        self.records.append(record)


@pytest.fixture
def notebook(monkeypatch: pytest.MonkeyPatch) -> list[float]:
    """Runs a test in notebook mode, on a clock set by the test."""
    clock = [1000.0]
    monkeypatch.setattr(byron_logging, 'notebook_mode', True)
    monkeypatch.setattr(byron_logging.time, 'monotonic', lambda: clock[0])
    return clock


def test_notebook_logs_instead_of_drawing(recorder: _Recorder, notebook: list[float]) -> None:
    """In a notebook, a bar logs when it starts, moves by 10%, and stops."""
    with byron_logging.start_progress("Gen [x]", total=100) as bar:
        assert bar.is_shown and bar.task_id is None
        assert byron_logging._progress is None  # nothing drawn
        for completed in range(1, 101):
            byron_logging.progress(completed=completed)
    messages = [r.getMessage() for r in recorder.records]
    assert messages[0] == "Gen [x]: started 0/100 (0%) ┈ 0:00:00"
    assert messages[1] == "Gen [x]: 10/100 (10%) ┈ 0:00:00"
    assert messages[-2] == "Gen [x]: 100/100 (100%) ┈ 0:00:00"
    assert messages[-1] == "Gen [x]: ended 100/100 (100%) ┈ 0:00:00"
    assert len(messages) == 12
    assert all(r.levelno == logging.INFO and r.markup is False for r in recorder.records)


def test_notebook_logs_after_a_minute(recorder: _Recorder, notebook: list[float]) -> None:
    """Without 10% of progress, or without a total, a bar logs every 60 s."""
    byron_logging.start_progress("Slow")  # no total
    byron_logging.progress(completed=1)
    notebook[0] += 59
    byron_logging.progress(completed=2)
    assert len(recorder.records) == 1  # only "started"
    notebook[0] += 1
    byron_logging.progress(completed=3)
    notebook[0] += 1
    byron_logging.progress(completed=4)
    byron_logging.stop_progress()
    assert [r.getMessage() for r in recorder.records] == [
        "Slow: started 0 ┈ 0:00:00",
        "Slow: 3 ┈ 0:01:00",
        "Slow: ended 4 ┈ 0:01:01",
    ]


def test_notebook_hidden_and_nested(recorder: _Recorder, notebook: list[float]) -> None:
    """Hidden bars log nothing; nested bars end the innermost first."""
    with byron_logging.start_progress("Outer", total=2):
        byron_logging.start_progress("Hidden", level=byron_logging.DEBUG)
        byron_logging.progress(completed=1)
        byron_logging.start_progress("Inner", total=4)
    assert [r.getMessage().split(' ┈ ')[0] for r in recorder.records] == [
        "Outer: started 0/2 (0%)",
        "Inner: started 0/4 (0%)",
        "Inner: ended 0/4 (0%)",
        "Outer: ended 0/2 (0%)",
    ]


#############################################################################
# setup_logger


def _run(code: str) -> str:
    """Runs code in a fresh interpreter and returns its standard output."""
    result = subprocess.run(
        [sys.executable, '-W', 'ignore', '-c', textwrap.dedent(code)],
        capture_output=True,
        text=True,
        check=True,
    )
    return result.stdout.strip()


def test_import_sets_up_logging() -> None:
    """Without a previous setup, import byron sets up only its loggers."""
    out = _run("""
        import logging
        import byron
        from byron import logging as bl
        b, w = logging.getLogger('byron'), logging.getLogger('py.warnings')
        print(logging.getLogger().handlers == [], b.handlers == [bl._handler],
              b.propagate, w.handlers == [bl._warnings_handler], w.propagate)
    """)
    assert out == "True True False True False"


def test_import_keeps_the_setup_of_the_host() -> None:
    """With a previous setup, import byron changes no logger."""
    out = _run("""
        import logging
        logging.basicConfig(level=logging.ERROR)
        mine = logging.NullHandler()
        logging.getLogger('py.warnings').addHandler(mine)
        import byron
        b, w = logging.getLogger('byron'), logging.getLogger('py.warnings')
        print(len(logging.getLogger().handlers), b.handlers, b.level,
              b.propagate, w.handlers == [mine], w.propagate)
    """)
    assert out == "1 [] 0 True True True"


def test_setup_logger_is_idempotent() -> None:
    """Calling setup_logger again adds nothing and keeps the level."""
    out = _run("""
        import logging
        logging.basicConfig()
        mine = logging.NullHandler()
        logging.getLogger('py.warnings').addHandler(mine)
        import byron
        from byron import logging as bl
        byron.setup_logger()
        bl.set_level(bl.ERROR)
        byron.setup_logger()
        byron.setup_logger()
        b, w = logging.getLogger('byron'), logging.getLogger('py.warnings')
        print(len(logging.getLogger().handlers), b.handlers == [bl._handler],
              b.level == bl.ERROR, w.handlers == [mine, bl._warnings_handler])
    """)
    assert out == "1 True True True"


def test_notebook_width_is_read_at_every_output(monkeypatch: pytest.MonkeyPatch) -> None:
    """The console of a notebook reads its width from the environment."""
    console = byron_logging._NotebookConsole(force_jupyter=False, force_terminal=True)
    monkeypatch.delenv('JUPYTER_COLUMNS', raising=False)
    monkeypatch.delenv('COLUMNS', raising=False)
    assert console.width == 115
    monkeypatch.setenv('COLUMNS', '60')
    assert console.width == 60
    monkeypatch.setenv('JUPYTER_COLUMNS', '90')
    assert console.width == 90


def test_notebook_detection_needs_ipython() -> None:
    """A module named 'jupyter' alone does not turn on the notebook mode."""
    out = _run("""
        import sys, types
        sys.modules['jupyter_fake'] = types.ModuleType('jupyter_fake')
        from byron.global_symbols import notebook_mode
        print(notebook_mode)
    """)
    assert out == "False"
