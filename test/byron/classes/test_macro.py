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

import math

import pytest

import byron
from byron.classes.macro import Macro, ValueBag
from byron.classes.node_view import NodeView


def test_macro_init():
    m = Macro()
    assert isinstance(m, Macro)


def test_macro_text():
    m = Macro()
    m.TEXT = "Sample text"
    assert m.text == "Sample text"


def test_macro_parameter_types():
    m = Macro()
    m.PARAMETERS = {"param1": int, "param2": str}
    assert m.parameter_types == {"param1": int, "param2": str}


def test_macro_dump():
    m = Macro()
    m.TEXT = "Hello, {name}"
    parameters = ValueBag({'name': 'World'})
    assert m.dump(parameters) == "Hello, World"


def test_macro_is_correct_valid():
    m = Macro()
    ref = object()
    nv = NodeView(ref)
    assert m.is_correct(nv) == True


def test_macro_shannon():
    m = Macro()
    assert isinstance(m.shannon, list)


def test_macro_is_name_valid_true():
    assert Macro.is_name_valid("valid_name123") == True


def test_macro_is_name_valid_false():
    assert Macro.is_name_valid("123Invalid") == False


def test_macro_handle_complex_parameter_types():
    m = Macro()
    m.PARAMETERS = {"param1": list, "param2": dict}
    assert m.parameter_types == {"param1": list, "param2": dict}


def test_macro_shannon_complexity():
    m = Macro()
    m.TEXT = "More {complex} example"
    parameters = ValueBag({'complex': 'complex_value'})
    complexity = calculate_shannon_index(m.dump(parameters))
    assert complexity > 0  # Shannon index should be greater than zero for non-trivial strings


def test_macro_output_regularity_and_randomness():
    m = Macro()
    m.TEXT = "Random {value}"
    outputs = set()
    for _ in range(100):  # Generate a number of outputs
        parameters = ValueBag({'value': byron.rrandom.random_int(0, 101)})  # Generate random values
        outputs.add(m.dump(parameters))
    assert len(outputs) > 1  # Check for multiple unique outputs


def calculate_shannon_index(text):
    probability_dict = {char: float(text.count(char)) / len(text) for char in set(text)}
    shannon_index = -sum(p * math.log(p, 2) for p in probability_dict.values())
    return shannon_index


def test_macro_error_on_incorrect_formatting():
    m = Macro()
    m.TEXT = "This is a {broken} example"
    with pytest.raises(KeyError):  # Correct exception type for missing keys in format
        m.dump(ValueBag({}))


if __name__ == "__main__":
    pytest.main()
