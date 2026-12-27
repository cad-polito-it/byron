# This file is part of Byron v0.8 <https://pypi.org/project/byron/>
# Copyright (c) 2023-26 Giovanni Squillero and Alberto Tonda
# SPDX-License-Identifier: Apache-2.0

import io
import logging
import subprocess
import sys
import textwrap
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
def no_bars(monkeypatch: pytest.MonkeyPatch) -> Iterator[None]:
    """Starts and ends each test without progress bars, at level INFO.

    The bars are drawn, outside a notebook, although pytest captures the
    output.
    """
    monkeypatch.setattr(byron_logging, '_draw_bars', True)
    monkeypatch.setattr(byron_logging, '_no_bars_reason', '')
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
        def update(self, task_id: int, **kwargs: object) -> None:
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


def test_warnings_do_not_go_through_the_logger() -> None:
    """Byron leaves the Python warnings alone: they are not logged."""
    out = _run("""
        import logging
        import byron
        # logging.captureWarnings(True) keeps the replaced function here
        print(logging.getLogger('py.warnings').handlers == [], logging._warnings_showwarning is None)
    """)
    assert out == "True True"


@pytest.fixture
def notebook(monkeypatch: pytest.MonkeyPatch) -> list[float]:
    """Runs a test in notebook mode, on a clock set by the test."""
    clock = [1000.0]
    monkeypatch.setattr(byron_logging, 'notebook_mode', True)
    monkeypatch.setattr(byron_logging, '_draw_bars', False)
    monkeypatch.setattr(byron_logging.time, 'monotonic', lambda: clock[0])
    return clock


def test_notebook_logs_instead_of_drawing(recorder: _Recorder, notebook: list[float]) -> None:
    """In a notebook, a bar logs at the start, every 10 s, and at the stop."""
    with byron_logging.start_progress("[b]Gen[/b]", total=100) as bar:
        assert bar.is_shown and bar.task_id is None
        assert byron_logging._progress is None  # nothing drawn
        for completed in range(1, 101):
            notebook[0] += 1
            byron_logging.progress(completed=completed)
    messages = [r.getMessage() for r in recorder.records]
    assert messages[0] == "[b]Gen[/b]: 0/100 (0%) ┈ Elapsed: 0:00:00"
    assert messages[1] == "[b]Gen[/b]: 10/100 (10%) ┈ Elapsed: 0:00:10 ┈ ETA: 0:01:30 ┈ Speed: 1.00 s/step"
    assert messages[2] == "[b]Gen[/b]: 20/100 (20%) ┈ Elapsed: 0:00:20 ┈ ETA: 0:01:20 ┈ Speed: 1.00 s/step ≈"
    assert messages[-2] == "[b]Gen[/b]: 100/100 (100%) ┈ Elapsed: 0:01:40 ┈ Speed: 1.00 s/step ≈"
    # forced, with no new steps: no trend
    assert messages[-1] == "[b]Gen[/b]: 100/100 (100%) ┈ Elapsed: 0:01:40 ┈ Speed: 1.00 s/step"
    assert len(messages) == 12
    # the markup is left to the handler
    assert all(r.levelno == logging.INFO and not hasattr(r, 'markup') for r in recorder.records)
    assert bar not in byron_logging.LOG_LAPSES


def test_notebook_logs_the_last_state(recorder: _Recorder, notebook: list[float]) -> None:
    """A bar stopped too soon after its last message still logs its state."""
    byron_logging.start_progress("Slow")  # no total
    byron_logging.progress(completed=1)
    notebook[0] += 9
    byron_logging.progress(completed=2)
    assert len(recorder.records) == 1  # only the one of the start
    notebook[0] += 1
    byron_logging.progress(completed=3)
    notebook[0] += 1
    byron_logging.progress(completed=4)
    byron_logging.stop_progress()
    assert [r.getMessage() for r in recorder.records] == [
        "Slow: 0 ┈ Elapsed: 0:00:00",
        "Slow: 3 ┈ Elapsed: 0:00:10 ┈ Speed: 3.33 s/step",
        "Slow: 4 ┈ Elapsed: 0:00:11 ┈ Speed: 2.75 s/step ↓",
    ]


def test_notebook_eta_and_mean_step(recorder: _Recorder, notebook: list[float]) -> None:
    """The ETA and the pace count only the steps done by the bar."""
    byron_logging.start_progress("Resumed", total=100, completed=40)
    notebook[0] += 20
    byron_logging.progress(completed=50)
    byron_logging.stop_progress()  # before the total: no ETA on the last line
    byron_logging.start_progress("Fast", total=2000)
    notebook[0] += 10
    byron_logging.progress(completed=1000)
    assert [r.getMessage() for r in recorder.records] == [
        "Resumed: 40/100 (40%) ┈ Elapsed: 0:00:00",
        "Resumed: 50/100 (50%) ┈ Elapsed: 0:00:20 ┈ ETA: 0:01:40 ┈ Speed: 2.00 s/step",
        "Resumed: 50/100 (50%) ┈ Elapsed: 0:00:20 ┈ Speed: 2.00 s/step",
        "Fast: 0/2000 (0%) ┈ Elapsed: 0:00:00",
        "Fast: 1000/2000 (50%) ┈ Elapsed: 0:00:10 ┈ ETA: 0:00:10 ┈ Speed: 100.0 steps/s",
    ]


@pytest.mark.parametrize(
    'updates, speeds',
    [
        # (seconds, completed) of each update, and the speeds then logged
        ([(10, 10), (10, 15), (10, 29)], ["1.00 s/step", "1.33 s/step ↑", "1.03 s/step ↓"]),
        ([(100, 100), (10, 110), (10, 119)], ["1.00 s/step", "1.00 s/step ≈", "1.01 s/step ↑"]),
        # with steps per second, the arrow follows the rate
        ([(10, 100), (10, 400), (10, 450)], ["10.0 steps/s", "20.0 steps/s ↑", "15.0 steps/s ↓"]),
        # a dropped message is not the reference of the next one
        ([(10, 10), (5, 11), (5, 18)], ["1.00 s/step", "1.11 s/step ↑"]),
        # nor is a message without new steps
        ([(10, 10), (10, 10), (10, 20)], ["1.00 s/step", "2.00 s/step", "1.50 s/step ↑"]),
    ],
)
def test_notebook_speed_trend(
    recorder: _Recorder, notebook: list[float], updates: list[tuple[int, int]], speeds: list[str]
) -> None:
    """The speed shows whether it is going up, down, or about constant."""
    byron_logging.start_progress("Trend", total=1000)
    for seconds, completed in updates:
        notebook[0] += seconds
        byron_logging.progress(completed=completed)
    assert [r.getMessage().split("Speed: ")[1] for r in recorder.records[1:]] == speeds


def test_notebook_hidden_and_nested(recorder: _Recorder, notebook: list[float]) -> None:
    """Hidden bars log nothing; nested bars have their own clocks."""
    with byron_logging.start_progress("Outer", total=2):
        byron_logging.start_progress("Hidden", level=byron_logging.DEBUG)
        byron_logging.progress(completed=1)
        byron_logging.start_progress("Inner", total=4)
    assert [r.getMessage().split(' ┈ ')[0] for r in recorder.records] == [
        "Outer: 0/2 (0%)",
        "Inner: 0/4 (0%)",
        "Inner: 0/4 (0%)",
        "Outer: 0/2 (0%)",
    ]


class _Terminal(io.StringIO):
    def isatty(self) -> bool:
        return True


@pytest.mark.parametrize(
    'output, interactive, notebook_mode, reason',
    [
        (_Terminal, True, False, ''),
        (_Terminal, False, False, 'non-interactive terminal'),  # e.g., dumb
        (io.StringIO, True, False, 'redirected output'),  # with FORCE_COLOR
        (_Terminal, True, True, 'in a notebook'),
    ],
)
def test_setup_logger_decides_to_draw(
    monkeypatch: pytest.MonkeyPatch, output: type, interactive: bool, notebook_mode: bool, reason: str
) -> None:
    """The bars are drawn only on a console, as found by setup_logger."""
    monkeypatch.setattr(sys, 'stdout', output())
    monkeypatch.setattr(byron_logging._console, 'is_interactive', interactive)
    monkeypatch.setattr(byron_logging, 'notebook_mode', notebook_mode)
    byron_logging.setup_logger()
    assert (byron_logging._draw_bars, byron_logging._no_bars_reason) == (not reason, reason)


def test_setup_logger_without_force_sets_the_flags(monkeypatch: pytest.MonkeyPatch) -> None:
    """With logging already set up, `force=False` changes only the flags."""
    handlers, level = list(byron_logging.logger.handlers), byron_logging.get_level()
    monkeypatch.setattr(sys, 'stdout', _Terminal())
    monkeypatch.setattr(byron_logging._console, 'is_interactive', True)
    monkeypatch.setattr(byron_logging, '_draw_bars', False)
    byron_logging.setup_logger(force=False)
    assert byron_logging._draw_bars
    assert (byron_logging.logger.handlers, byron_logging.get_level()) == (handlers, level)


def test_redirected_output_logs_the_bars(recorder: _Recorder, monkeypatch: pytest.MonkeyPatch) -> None:
    """Without a console, a bar is logged as in a notebook."""
    monkeypatch.setattr(sys, 'stdout', io.StringIO())
    byron_logging.setup_logger()
    with byron_logging.start_progress("File", total=2) as bar:
        assert bar.is_shown and bar.task_id is None
        assert byron_logging._progress is None  # nothing drawn
        byron_logging.progress(completed=1)
    messages = [r.getMessage().split(' ┈ ')[0] for r in recorder.records]
    assert messages == ["File: 0/2 (0%)", "File: 1/2 (50%)"]


def test_hesitant_log_clocks(recorder: _Recorder, notebook: list[float]) -> None:
    """Clocks do not hold each other back, and a lapse of 0 always logs."""
    first, second = object(), object()
    for clock, lapse in ((first, 5), (second, 5), (first, 5), (first, 0)):
        byron_logging.hesitant_log(lapse, byron_logging.INFO, "%s", lapse, clock=clock)
    assert [r.getMessage() for r in recorder.records] == ["5", "5", "0"]


#############################################################################
# setup_logger


def _run(code: str, *flags: str) -> str:
    """Runs code in a fresh interpreter and returns the last line it prints."""
    result = subprocess.run(
        [sys.executable, *flags, '-W', 'ignore', '-c', textwrap.dedent(code)],
        capture_output=True,
        encoding='utf-8',
        check=True,
    )
    return result.stdout.strip().splitlines()[-1]


@pytest.mark.parametrize(
    'statement, welcomed',
    [
        ('import byron', True),
        ('import byron as b', True),
        ('def f():\n    import byron\nf()', True),
        ('from byron import logging', False),
        ('from byron import *', False),
        ('import byron.operators', False),
        ('from byron.auto import byron', False),
        ('import byron.auto', False),
        ('from byron.debug import byron', False),
        ('import byron.notebook', False),
    ],
)
def test_only_a_plain_import_shows_the_welcome(statement: str, welcomed: bool) -> None:
    """Only a bare `import byron` shows the welcome."""
    result = subprocess.run(
        [sys.executable, '-W', 'ignore', '-c', statement], capture_output=True, encoding='utf-8', check=True
    )
    assert ('This is Byron' in result.stderr) == welcomed
    assert not result.stdout


def test_import_sets_up_logging() -> None:
    """Without a previous setup, import byron sets up only its loggers."""
    out = _run("""
        import logging
        import byron
        from byron import logging as bl
        b = logging.getLogger('byron')
        print(logging.getLogger().handlers == [], b.handlers == [bl._handler], b.propagate)
    """)
    assert out == "True True False"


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
              b.level == bl.ERROR, w.handlers == [mine])
    """)
    assert out == "1 True True True"


@pytest.mark.parametrize('flags', [(), ('-O',)])
@pytest.mark.parametrize(
    ('call', 'expected'),
    [
        ("bl.warning('[b]x[/b] %s', '[red]3[/]')", 'x 3'),
        ("byron.logger.warning('[b]x[/]')", 'x'),
        ("bl.warning('oops [/b]')", 'oops [/b]'),  # not valid markup
        ("bl.warning('[b]x[/b]', extra={'markup': False})", '[b]x[/b]'),
    ],
)
def test_markup_is_stripped_without_rich(call: str, expected: str, flags: tuple[str, ...]) -> None:
    """The handlers of the application get plain text."""
    out = _run(
        f"""
        import logging, sys
        logging.basicConfig(stream=sys.stdout, format='%(message)s')
        import byron
        from byron import logging as bl
        {call}
        """,
        *flags,
    )
    assert out == expected


@pytest.mark.parametrize('flags', [(), ('-O',)])
def test_welcome_is_printed_on_stderr(flags: tuple[str, ...]) -> None:
    """Plain text on stderr, whatever the logging, `-O` included."""
    result = subprocess.run(
        [sys.executable, *flags, '-W', 'ignore', '-c', 'import logging; logging.basicConfig(); import byron'],
        capture_output=True,
        encoding='utf-8',
        check=True,
    )
    assert result.stderr.startswith('This is Byron')
    assert result.stderr.splitlines()[-1].startswith('Env:')
    assert not result.stdout


@pytest.mark.parametrize(
    'level, reason, handled, expected',
    [
        ('INFO', '', True, 'Level INFO · showing progress bars'),
        ('INFO', 'in a notebook', True, 'Level INFO · not showing progress bars (in a notebook)'),
        ('INFO', 'redirected output', True, 'Level INFO · not showing progress bars (redirected output)'),
        ('WARNING', 'in a notebook', True, 'Level WARNING · not showing progress bars'),
        ('INFO', '', False, 'Level INFO (⚠️ not handled by Byron) · showing progress bars'),
    ],
)
def test_log_description(
    monkeypatch: pytest.MonkeyPatch, level: str, reason: str, handled: bool, expected: str
) -> None:
    """The welcome tells the level, the handler and the progress bars."""
    byron_logging.set_level(level)
    monkeypatch.setattr(byron_logging, '_no_bars_reason', reason)
    if not handled:
        monkeypatch.setattr(byron_logging.logger, 'handlers', [])
    assert byron._log_description() == 'Log:  ' + expected


@pytest.mark.parametrize(('encoding', 'symbol'), [('utf-8', '⚠️'), ('cp1252', '!!')])
def test_welcome_warns_if_not_handled(monkeypatch: pytest.MonkeyPatch, encoding: str, symbol: str) -> None:
    """The warning follows the level, with a symbol the stream can encode."""
    monkeypatch.setattr(byron_logging.logger, 'handlers', [])
    raw = io.BytesIO()
    stream = io.TextIOWrapper(raw, encoding=encoding)
    byron.welcome(file=stream)
    stream.flush()
    lines = raw.getvalue().decode(encoding).splitlines()
    assert lines[2].startswith('Mode: ')
    assert lines[3].startswith('Log:  Level ') and f' ({symbol} not handled by Byron) · ' in lines[3]


def test_welcome_on_a_file(capsys: pytest.CaptureFixture[str]) -> None:
    """The welcome goes on the stream given, and nowhere else."""
    stream = io.StringIO()
    byron.welcome(file=stream)
    assert stream.getvalue().startswith('This is Byron')
    assert '[bold]' not in stream.getvalue()
    assert capsys.readouterr() == ('', '')


def test_rich_is_active_after_setup_logger() -> None:
    """The flag follows setup_logger, and the markup is kept from then on."""
    assert _run("import byron; print(byron.logging._rich_is_active)") == "True"
    out = _run("""
        import logging
        logging.basicConfig()
        import byron
        from byron import logging as bl
        before = bl._rich_is_active
        byron.setup_logger()
        record = logging.makeLogRecord({'msg': '[b]x[/b]'})
        bl._strip_markup(record)
        print(before, bl._rich_is_active, record.msg)
    """)
    assert out == "False True [b]x[/b]"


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


def test_logger_set_level_is_deprecated_but_works() -> None:
    """`byron.logger.setLevel` warns, then does what `set_level` does."""
    before = byron_logging.get_level()
    try:
        with pytest.warns(DeprecationWarning, match='set_level'):
            byron.logger.setLevel('debug')  # a name, as `set_level` takes it
        assert byron_logging.get_level() == byron_logging.DEBUG
        with pytest.warns(DeprecationWarning, match='set_level'):
            byron.logger.setLevel(level=byron_logging.ERROR)
        assert byron_logging.get_level() == byron_logging.ERROR
    finally:
        byron_logging.set_level(before)
