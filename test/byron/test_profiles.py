# This file is part of Byron v0.8 <https://pypi.org/project/byron/>
# Copyright (c) 2023-26 Giovanni Squillero and Alberto Tonda
# SPDX-License-Identifier: Apache-2.0

"""Tests for `byron.profiles` and `from byron.<profile> import byron`."""

import os
import subprocess
import sys
import warnings
from collections.abc import Iterator

import pytest

from byron import global_symbols, profiles
from byron import logging as byron_logging
from byron.user_messages.messaging import ByronFriendlyWarning, ByronPerformanceWarning


@pytest.fixture(autouse=True)
def restore(monkeypatch: pytest.MonkeyPatch) -> Iterator[None]:
    """Restores the level, the warnings filters, the notebook width and the
    profile state."""
    level = byron_logging.get_level()
    monkeypatch.setattr(profiles, '_state', profiles._State())
    monkeypatch.setattr(byron_logging, '_own_level', byron_logging._own_level)
    monkeypatch.setattr(byron_logging, '_notebook_default_width', byron_logging._notebook_default_width)
    with warnings.catch_warnings():
        yield
    byron_logging.set_level(level)


@pytest.mark.parametrize(
    ('notebook', 'paranoia', 'expected'),
    [(True, True, 'notebook'), (True, False, 'notebook'), (False, True, 'debug'), (False, False, 'production')],
)
def test_auto_profile(monkeypatch: pytest.MonkeyPatch, notebook: bool, paranoia: bool, expected: str) -> None:
    monkeypatch.setattr(global_symbols, 'notebook_mode', notebook)
    monkeypatch.setattr(global_symbols, 'paranoia_mode', paranoia)
    assert profiles.auto_profile() == expected


@pytest.mark.parametrize(
    ('name', 'level'),
    [('notebook', byron_logging.INFO), ('debug', byron_logging.INFO), ('production', byron_logging.WARNING)],
)
def test_explicit_profile_sets_the_level(monkeypatch: pytest.MonkeyPatch, name: str, level: int) -> None:
    byron_logging.set_level(byron_logging.CRITICAL)
    monkeypatch.setattr(byron_logging, '_own_level', byron_logging.CRITICAL)  # as if Byron set it
    with warnings.catch_warnings():
        warnings.simplefilter('ignore')  # the mismatch warnings
        profiles.apply_profile(name)
    assert byron_logging.get_level() == level
    assert profiles.current_profile() == name


@pytest.mark.parametrize('name', ['notebook', 'debug', 'production'])
def test_explicit_profile_keeps_the_level_of_the_application(monkeypatch: pytest.MonkeyPatch, name: str) -> None:
    monkeypatch.setattr(byron_logging, '_own_level', byron_logging.INFO)
    byron_logging.set_level(byron_logging.CRITICAL)  # set by the application
    with warnings.catch_warnings():
        warnings.simplefilter('ignore')  # the mismatch warnings
        profiles.apply_profile(name)
    assert byron_logging.get_level() == byron_logging.CRITICAL


@pytest.mark.parametrize(
    ('setup', 'expected'),
    [
        ('', 'INFO'),
        ("import logging; logging.getLogger('byron').setLevel('ERROR'); ", 'ERROR'),
        ("import logging; logging.basicConfig(level='ERROR'); ", 'ERROR'),
    ],
)
def test_import_keeps_the_level_of_the_application(setup: str, expected: str) -> None:
    """An explicit profile does not change a level set before the import."""
    statement = (
        f"{setup}from byron.debug import byron; import logging; "
        + "print(logging.getLevelName(logging.getLogger('byron').getEffectiveLevel()))"
    )
    result = subprocess.run(
        [sys.executable, '-c', statement],
        capture_output=True,
        encoding='utf-8',
        timeout=60,
        env={k: v for k, v in os.environ.items() if k != 'PYTHONOPTIMIZE'},
    )
    assert result.returncode == 0, result.stderr
    assert result.stdout.strip() == expected, result.stderr


def test_auto_keeps_the_level() -> None:
    byron_logging.set_level(byron_logging.CRITICAL)
    profiles.apply_profile('auto')
    assert byron_logging.get_level() == byron_logging.CRITICAL
    assert profiles.current_profile() == f"{profiles.auto_profile()} (auto)"


@pytest.mark.parametrize(('paranoia', 'explicit'), [(True, False), (True, True), (False, False)])
def test_paranoia_warning(monkeypatch: pytest.MonkeyPatch, paranoia: bool, explicit: bool) -> None:
    """Once, only with the checks on and no explicit profile requested."""
    monkeypatch.setattr(global_symbols, 'test_mode', False)
    monkeypatch.setattr(global_symbols, 'main_process', True)
    monkeypatch.setattr(global_symbols, 'notebook_mode', False)
    monkeypatch.setattr(global_symbols, 'paranoia_mode', paranoia)
    with warnings.catch_warnings(record=True) as caught:
        warnings.simplefilter('always')
        profiles._paranoia_warning(explicit=explicit)
        profiles._paranoia_warning(explicit=explicit)  # never twice
    expected = 1 if paranoia and not explicit else 0
    assert sum(issubclass(w.category, ByronPerformanceWarning) for w in caught) == expected


@pytest.mark.parametrize(('profile', 'shown'), [('notebook', True), ('debug', True), ('production', False)])
def test_package_warnings(monkeypatch: pytest.MonkeyPatch, profile: str, shown: bool) -> None:
    """A missing package is reported once, except in production."""
    monkeypatch.setattr(global_symbols, 'matplotlib_available', False)
    monkeypatch.setattr(global_symbols, 'joblib_available', True)
    monkeypatch.setattr(global_symbols, 'psutil_available', True)
    with warnings.catch_warnings(record=True) as caught:
        warnings.simplefilter('always')
        profiles._package_warnings(profile)
        profiles._package_warnings(profile)  # never twice
    assert [str(w.message).strip() for w in caught] == (
        ["No 'matplotlib': plotting of individuals will not be available."] if shown else []
    )


@pytest.mark.parametrize(
    ('statement', 'shown'),
    [
        ('import byron', True),
        ('from byron.debug import byron', True),
        ('from byron.notebook import byron', True),
        ('from byron.production import byron', False),
    ],
)
def test_import_reports_missing_packages(statement: str, shown: bool) -> None:
    """The profile being imported decides, though 'auto' runs first."""
    result = subprocess.run(
        [sys.executable, '-c', f"import sys; sys.modules['matplotlib'] = None; {statement}"],
        capture_output=True,
        encoding='utf-8',
        timeout=60,
        env={k: v for k, v in os.environ.items() if k != 'PYTHONOPTIMIZE'},
    )
    assert result.returncode == 0, result.stderr
    assert ("No 'matplotlib'" in result.stderr) == shown, result.stderr


def test_explicit_profile_after_import_reports_missing_packages() -> None:
    """With '-O', 'import byron' picks 'production', which reports nothing;
    an explicit 'notebook' or 'debug' applied later still does."""
    statement = "import sys; sys.modules['matplotlib'] = None; import byron; from byron.debug import byron"
    result = subprocess.run(
        [sys.executable, '-O', '-c', statement],
        capture_output=True,
        encoding='utf-8',
        timeout=60,
        env={k: v for k, v in os.environ.items() if k != 'PYTHONOPTIMIZE'},
    )
    assert result.returncode == 0, result.stderr
    assert "No 'matplotlib'" in result.stderr, result.stderr


@pytest.mark.parametrize(
    ('name', 'notebook', 'paranoia', 'expected'),
    [
        ('debug', False, True, []),
        ('debug', True, True, ["Profile 'debug' in a notebook"]),
        ('debug', True, False, ["Profile 'debug' with optimization", "Profile 'debug' in a notebook"]),
        ('notebook', True, True, []),
        ('notebook', False, True, ["Profile 'notebook' outside a notebook"]),
    ],
)
def test_mismatches(
    monkeypatch: pytest.MonkeyPatch, name: str, notebook: bool, paranoia: bool, expected: list[str]
) -> None:
    """Each way a profile does not suit the interpreter gives a warning."""
    monkeypatch.setattr(global_symbols, 'notebook_mode', notebook)
    monkeypatch.setattr(global_symbols, 'paranoia_mode', paranoia)
    monkeypatch.setattr(profiles, '_package_warnings', lambda profile: None)
    with warnings.catch_warnings(record=True) as caught:
        warnings.simplefilter('always')
        profiles.apply_profile(name)
    messages = [str(w.message) for w in caught if issubclass(w.category, RuntimeWarning)]
    assert len(messages) == len(expected)
    assert all(e in m for e, m in zip(expected, messages, strict=True))


@pytest.mark.parametrize(
    ('flags', 'statement', 'mismatch', 'paranoia'),
    [
        ([], 'import byron', None, True),
        (['-O'], 'import byron', None, False),
        ([], 'import byron.operators', None, True),
        ([], 'from byron.auto import byron', None, True),
        (['-O'], 'from byron.auto import byron', None, False),
        ([], 'from byron.debug import byron', None, False),
        (['-O'], 'from byron.debug import byron', "Profile 'debug' with optimization", False),
        (['-OO'], 'from byron.debug import byron', "Profile 'debug' with optimization", False),
        ([], 'from byron.production import byron', "Profile 'production' without optimization", False),
        (['-O'], 'from byron.production import byron', None, False),
        (['-OO'], 'from byron.production import byron', None, False),
        ([], 'from byron.notebook import byron', "Profile 'notebook' outside a notebook", False),
        (['-O'], 'from byron.notebook import byron', "Profile 'notebook' with optimization", False),
    ],
)
def test_import_warnings(flags: list[str], statement: str, mismatch: str | None, paranoia: bool) -> None:
    """An explicit profile warns if it does not suit the interpreter; a
    plain import warns about the paranoia checks, once."""
    result = subprocess.run(
        [sys.executable, *flags, '-c', statement],
        capture_output=True,
        encoding='utf-8',
        timeout=60,
        env={k: v for k, v in os.environ.items() if k != 'PYTHONOPTIMIZE'},  # only the flags given
    )
    output = result.stderr  # Python writes the warnings on stderr
    assert result.returncode == 0, output
    text = ' '.join(output.split())
    assert text.count('ByronPerformanceWarning') == (1 if paranoia else 0), output
    if mismatch is None:
        assert 'RuntimeWarning' not in text.replace('ByronPerformanceWarning', ''), output
    else:
        assert mismatch in text, output


@pytest.mark.parametrize(
    ('setup', 'statement', 'flags', 'shown'),
    [
        ('', 'import byron', [], False),
        ('logging.basicConfig()', 'import byron', [], True),
        ("logging.getLogger('byron').addHandler(logging.NullHandler())", 'import byron', [], True),
        ('logging.basicConfig()', 'from byron.debug import byron', [], False),
        ('logging.basicConfig()', 'from byron.notebook import byron', [], False),
        ('logging.basicConfig()', 'from byron.auto import byron', [], False),
        ('logging.basicConfig()', 'from byron import logging', [], False),
        ('logging.basicConfig()', 'from byron.production import byron', [], False),
        ('logging.basicConfig()', 'import byron', ['-O'], False),
    ],
)
def test_import_reports_logging_already_set_up(setup: str, statement: str, flags: list[str], shown: bool) -> None:
    """A friendly warning, after a bare import, if logging was set up."""
    result = subprocess.run(
        [sys.executable, *flags, '-c', f"import logging; {setup}\n{statement}"],
        capture_output=True,
        encoding='utf-8',
        timeout=60,
        env={k: v for k, v in os.environ.items() if k != 'PYTHONOPTIMIZE'},  # only the flags given
    )
    assert result.returncode == 0, result.stderr
    assert result.stderr.count('Logging is already set up') == int(shown), result.stderr
    assert (ByronFriendlyWarning.__name__ in result.stderr) == shown, result.stderr
