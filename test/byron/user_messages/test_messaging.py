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

import warnings

import pytest

import byron
from byron.user_messages.messaging import syntax_warning_hint


def test_messaging():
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
