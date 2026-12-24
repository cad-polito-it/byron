# This file is part of Byron v0.8 <https://pypi.org/project/byron/>
# Copyright (c) 2023-26 Giovanni Squillero and Alberto Tonda
# SPDX-License-Identifier: Apache-2.0

import warnings

import pytest

import byron
from byron.user_messages.messaging import syntax_warning_hint


def test_messaging() -> None:
    with pytest.deprecated_call():
        byron.user_messages.deprecation_warning("This feature is deprecated.")

    with pytest.warns(UserWarning):
        byron.user_messages.user_warning("This code may have unexpected behavior for end users.")

    with pytest.warns(RuntimeWarning):
        byron.user_messages.performance_warning("This code may be slow.")

    with pytest.warns(RuntimeWarning):
        byron.user_messages.runtime_warning("This code may have unexpected behavior.")

    with pytest.warns(SyntaxWarning):
        byron.user_messages.syntax_warning("This code may have syntax errors or other issues.")


def test_friendly_warnings(monkeypatch: pytest.MonkeyPatch) -> None:
    """Hints are ByronFriendlyWarnings, silenced by a warnings filter."""
    monkeypatch.setattr(byron.user_messages.messaging, 'test_mode', False)
    with warnings.catch_warnings(record=True) as caught:
        warnings.simplefilter('always')
        assert syntax_warning_hint("a hint")
    hints = [str(w.message) for w in caught if issubclass(w.category, byron.ByronFriendlyWarning)]
    assert any('a hint' in h for h in hints)
    assert any("warnings.filterwarnings('ignore', category=byron.ByronFriendlyWarning)" in h for h in hints)
    with warnings.catch_warnings(record=True) as caught:
        warnings.simplefilter('always')
        warnings.filterwarnings('ignore', category=byron.ByronFriendlyWarning)
        assert syntax_warning_hint("a hint")
    assert caught == []


def test_no_friendly_warnings_under_test() -> None:
    """The test suite never shows hints."""
    with warnings.catch_warnings(record=True) as caught:
        warnings.simplefilter('always')
        assert syntax_warning_hint("a hint")
    assert caught == []
