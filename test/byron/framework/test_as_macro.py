# This file is part of Byron v0.8 <https://pypi.org/project/byron/>
# Copyright (c) 2023-26 Giovanni Squillero and Alberto Tonda
# SPDX-License-Identifier: Apache-2.0

"""Tests of `as_macro`, the cast of a string to a fixed macro, and of the
factories that use it."""

import pytest

import byron
from byron.classes.macro import Macro
from byron.operators.initializers import generate_individual


def body(top_frame: type) -> list[str]:
    """Returns the lines of the dump of a random individual, but the header."""
    byron.rrandom.seed(42)
    individual = generate_individual(top_frame=top_frame)
    return [line for line in individual.dump().splitlines() if line and not line.startswith(';')]


def test_a_string_becomes_an_auto_macro() -> None:
    m = byron.f.as_macro('cast_nop')
    assert issubclass(m, Macro)
    assert 'Auto#' in m.BYRON_CLASS_NAME
    assert m.TEXT == 'cast_nop'
    assert m.EXTRA_PARAMETERS == {}
    assert byron.f.as_macro('cast_nop') is m


def test_a_macro_is_returned_as_it_is() -> None:
    m = byron.f.macro('cast_fixed')
    assert byron.f.as_macro(m) is m
    assert 'Fixed#' in m.BYRON_CLASS_NAME
    # an explicit macro is not the cast of the same string
    assert byron.f.as_macro('cast_fixed') is not m


def test_sequences_cast_strings() -> None:
    m = byron.f.macro('cast_middle')
    top_frame = byron.f.sequence(['cast_first', m, 'cast_last'])
    assert body(top_frame) == ['cast_first', 'cast_middle', 'cast_last']


def test_bunches_cast_strings() -> None:
    assert body(byron.f.bunch('cast_only', size=3)) == ['cast_only'] * 3
    lines = body(byron.f.bunch(['cast_x', byron.f.macro('cast_y')], size=6))
    assert len(lines) == 6
    assert set(lines) <= {'cast_x', 'cast_y'}


def test_braces_in_a_cast_string_are_literal() -> None:
    top_frame = byron.f.sequence(['func f() {', 'json = {"a": 1}', '}'])
    assert body(top_frame) == ['func f() {', 'json = {"a": 1}', '}']


def test_a_cast_string_still_replaces_known_placeholders() -> None:
    sub = byron.f.sequence(['func {_node}() {', byron.f.bunch(['x++'], size=2), '}'])
    call = byron.f.macro('call {f}', f=byron.f.global_reference(sub, creative_zeal=1.0))
    lines = body(byron.f.sequence([call]))
    assert lines[0].startswith('call n')
    name = lines[0].removeprefix('call ')
    assert f'func {name}() {{' in lines
    assert lines.count('}') == 1
    assert lines.count('x++') == 2
    assert not any('{_node}' in line for line in lines)


@pytest.mark.paranoia
def test_anything_else_is_rejected() -> None:
    with pytest.raises(Exception):
        byron.f.as_macro(42)
