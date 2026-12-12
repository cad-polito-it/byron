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
# v1 / January 2024 / Squillero (GX)

import pytest

import byron as byron


@pytest.fixture
def macro():
    class TestMacro(byron.classes.Macro):
        TEXT = "test"
        PARAMETERS = {}
        EXTRA_PARAMETERS = {}

    return TestMacro()


@pytest.fixture
def parameter_abc():
    class TestParameterABC(byron.classes.ParameterABC):
        def mutate(self, strength: float = 1.0) -> None:
            pass

    return TestParameterABC()


@pytest.fixture
def node_view():
    class TestNodeView(byron.classes.NodeView):
        def __init__(self):
            pass

    return TestNodeView()


def test_macro_initialization(macro):
    assert isinstance(macro, byron.classes.Macro)
    assert isinstance(macro, byron.classes.EvolvableABC)
    assert isinstance(macro, byron.classes.Checkable)
    assert macro.parameters == {}


def test_macro_eq(macro):
    same_macro = macro
    assert macro == same_macro

    different_macro = byron.classes.Macro()
    assert macro != different_macro


def test_macro_is_valid(macro, node_view):
    assert macro.is_valid(node_view)


def test_macro_text(macro):
    assert macro.text == "test"


def test_macro_extra_parameters(macro):
    assert macro.extra_parameters == {}


def test_macro_parameter_types(macro):
    assert macro.parameter_types == {}


def test_macro_str(macro):
    assert str(macro) == "TestMacro"


def test_macro_dump(macro):
    extra_parameters = byron.classes.ValueBag({"test": "value"})
    assert macro.dump(extra_parameters) == "test"


def test_macro_mutate(macro, parameter_abc):
    macro.parameters = {"test": parameter_abc}
    macro.mutate(0.5)


def test_macro_is_name_valid():
    assert byron.classes.Macro.is_name_valid("test")
    assert not byron.classes.Macro.is_name_valid(123)
