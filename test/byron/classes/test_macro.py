# This file is part of Byron v0.8 <https://pypi.org/project/byron/>
# Copyright (c) 2023-26 Giovanni Squillero and Alberto Tonda
# SPDX-License-Identifier: Apache-2.0

import math

import pytest

import byron
from byron.classes.macro import Macro, ValueBag
from byron.classes.node_view import NodeView


def _macro(**attributes: object) -> Macro:
    """Returns an instance of a macro subclass with the given class attributes.

    Macros use `__slots__`: their instances cannot get new attributes.
    """
    return type('TestMacro', (Macro,), attributes | {'__slots__': []})()


def test_macro_init() -> None:
    m = Macro()
    assert isinstance(m, Macro)


def test_macro_text() -> None:
    m = _macro(TEXT="Sample text")
    assert m.text == "Sample text"


def test_macro_parameter_types() -> None:
    m = _macro(PARAMETERS={"param1": int, "param2": str})
    assert m.parameter_types == {"param1": int, "param2": str}


def test_macro_dump() -> None:
    m = _macro(TEXT="Hello, {name}")
    parameters = ValueBag({'name': 'World'})
    assert m.dump(parameters) == "Hello, World"


def test_macro_is_correct_valid() -> None:
    m = Macro()
    ref = object()
    nv = NodeView(ref)
    assert m.is_correct(nv) == True


def test_macro_shannon() -> None:
    m = Macro()
    assert isinstance(m.shannon, list)


def test_macro_is_name_valid_true() -> None:
    assert Macro.is_name_valid("valid_name123") == True


def test_macro_is_name_valid_false() -> None:
    assert Macro.is_name_valid("123Invalid") == False


def test_macro_handle_complex_parameter_types() -> None:
    m = _macro(PARAMETERS={"param1": list, "param2": dict})
    assert m.parameter_types == {"param1": list, "param2": dict}


def test_macro_shannon_complexity() -> None:
    m = _macro(TEXT="More {complex} example")
    parameters = ValueBag({'complex': 'complex_value'})
    complexity = calculate_shannon_index(m.dump(parameters))
    assert complexity > 0  # Shannon index should be greater than zero for non-trivial strings


def test_macro_output_regularity_and_randomness() -> None:
    m = _macro(TEXT="Random {value}")
    outputs = set()
    for _ in range(100):  # Generate a number of outputs
        parameters = ValueBag({'value': byron.rrandom.random_int(0, 101)})  # Generate random values
        outputs.add(m.dump(parameters))
    assert len(outputs) > 1  # Check for multiple unique outputs


def calculate_shannon_index(text: str) -> float:
    probability_dict = {char: float(text.count(char)) / len(text) for char in set(text)}
    shannon_index = -sum(p * math.log(p, 2) for p in probability_dict.values())
    return shannon_index


def test_macro_error_on_incorrect_formatting() -> None:
    m = _macro(TEXT="This is a {broken} example")
    with pytest.raises(KeyError):  # Correct exception type for missing keys in format
        m.dump(ValueBag({}))


@pytest.mark.parametrize(
    'text, expected',
    [
        ('{v} {v:#x} {v:>4}|', '104 0x68  104|'),
        ('{s} {s!r} {s!r:>5}', "ab 'ab'  'ab'"),
        ('{w} {w:#x} {w!r}', '{w} {w:#x} {w!r}'),  # unknown
        ('{"kind": "x", "value": {v}}', '{"kind": "x", "value": 104}'),
        ('{v: "x"} {s:#x}', '{v: "x"} {s:#x}'),  # not valid for the value
        ('{v.real} {v:{s}}', '{v.real} {v:ab}'),  # only the inner one
    ],
)
def test_safe_format(text: str, expected: str) -> None:
    """Known bug L19: the format specifications were not applied."""
    m = _macro(TEXT=text, SAFE_FORMAT=True)
    assert m.dump(ValueBag({'v': 104, 's': 'ab'})) == expected


def test_safe_format_in_an_individual() -> None:
    """The specification reaches the value of the parameter."""
    macro = byron.g.macro('{"v": {v:#x}}', safe_format=True, v=byron.g.integer_parameter(104, 105))
    individual = byron.operators.initializers.generate_individual(top_frame=byron.g.sequence([macro]))
    assert individual.create_phenotype({'$dump_header': False}) == '{"v": 0x68}\n'


if __name__ == "__main__":
    pytest.main()
