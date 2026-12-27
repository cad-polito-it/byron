# This file is part of Byron v0.8 <https://pypi.org/project/byron/>
# Copyright (c) 2023-26 Giovanni Squillero and Alberto Tonda
# SPDX-License-Identifier: Apache-2.0

"""Tests of the math-like notation: `|` is an alternative, `+` a sequence,
and a list of one element a nested group."""

import os
import subprocess
import sys
import types
from unittest.mock import MagicMock, patch

import pytest

import byron
from byron.classes.frame import FrameAlternative, FrameBunch, FrameSequence, MacroBunch
from byron.classes.macro import Macro
from byron.classes.parameter import ParameterABC
from byron.classes.selement import SElement
from byron.operators.initializers import random_individual


def test_chains_are_flat() -> None:
    a, b, c = byron.g.macro('na'), byron.g.macro('nb'), byron.g.macro('nc')
    x, y, z = (byron.g.sequence([m]) for m in (a, b, c))
    for alternative in (x | y | z, x | (y | z), (x | y) | z):
        assert issubclass(alternative, FrameAlternative)
        assert alternative.ALTERNATIVES == (x, y, z)
    for sequence in (a + b + c, a + (b + c), (a + b) + c):
        assert issubclass(sequence, FrameSequence)
        assert sequence.SEQUENCE == (a, b, c)


def test_plus_binds_tighter_than_bar() -> None:
    a, b, c = byron.g.macro('pa'), byron.g.macro('pb'), byron.g.macro('pc')
    frame = a + b | c
    assert issubclass(frame, FrameAlternative)
    first, second = frame.ALTERNATIVES
    assert issubclass(first, FrameSequence) and first.SEQUENCE == (a, b)
    assert second is c


def test_square_brackets_nest() -> None:
    a, b, c, d = (byron.g.macro(f'g{x}') for x in 'abcd')
    ab, bc = a | b, b | c
    assert (a | [bc]).ALTERNATIVES == (a, bc)
    assert ([ab] | c).ALTERNATIVES == (ab, c)
    assert (d | [ab] | [bc] | a).ALTERNATIVES == (d, ab, bc, a)
    ab, bc = a + b, b + c
    assert (a + [bc]).SEQUENCE == (a, bc)
    assert ([ab] + c).SEQUENCE == (ab, c)
    assert (d + [ab] + d).SEQUENCE == (d, ab, d)
    # a group in a factory is its element, and groups can be nested
    assert byron.g.sequence([a, [bc]]).SEQUENCE == (a, bc)
    assert byron.g.bunch([a, [b]]).POOL == (a, b)
    assert (a | [[b]]).ALTERNATIVES == (a, b)
    assert byron.g.as_frame([ab]) is ab


def test_brackets_make_no_difference_between_operators() -> None:
    a, b, c = (byron.g.macro(f'h{x}') for x in 'abc')
    for frame in (a + (b | c), a + [b | c]):
        first, second = frame.SEQUENCE
        assert first is a and second.ALTERNATIVES == (b, c)


def test_two_groups_need_a_factory() -> None:
    a, b = byron.g.macro('ta'), byron.g.macro('tb')
    with pytest.raises(TypeError):
        [a | b] | [b | a]
    assert isinstance([a + b] + [b + a], list)


def test_explicit_and_named_elements_are_not_spliced() -> None:
    a, b, c = byron.g.macro('sa'), byron.g.macro('sb'), byron.g.macro('sc')
    explicit = byron.g.alternative([a, b])
    assert (explicit | c).ALTERNATIVES == (explicit, c)
    named = a | b
    named.baptize('notation_named_alternative')
    assert (named | c).ALTERNATIVES == (named, c)


def test_strings_are_cast() -> None:
    a = byron.g.macro('ca')
    first, second, third = ('cx' + a + 'cy').SEQUENCE
    assert first.TEXT == 'cx' and second is a and third.TEXT == 'cy'


@pytest.mark.paranoia
@pytest.mark.parametrize('nested', [['rb', 'rc'], [], ('rb', 'rc'), {'rb', 'rc'}, frozenset(['rb'])], ids=repr)
def test_nested_containers_are_rejected(nested: object) -> None:
    for factory in (byron.g.sequence, byron.g.alternative, byron.g.bunch):
        with pytest.raises(AssertionError, match='inside the grammar'):
            factory(['ra', nested])
    with pytest.raises(AssertionError, match='inside the grammar'):
        byron.g.as_frame(nested)


def test_other_operands_are_rejected() -> None:
    a, b = byron.g.macro('ua'), byron.g.macro('ub')
    for operation in (
        lambda: a - b,
        lambda: a + 1,
        lambda: a + ('b', 'c'),
        lambda: a | {'b', 'c'},
        lambda: 'b' + SElement,
    ):
        with pytest.raises(TypeError):
            operation()


def test_unions_are_still_unions() -> None:
    # annotations such as `SElement | None` must keep working
    for union in (SElement | None, ParameterABC | None, ParameterABC | Macro, byron.g.integer_parameter(0, 9) | None):
        assert isinstance(union, types.UnionType)


def test_set_order_does_not_depend_on_the_hash_seed() -> None:
    code = (
        "import warnings; warnings.simplefilter('ignore');"
        "import byron;"
        "print([m.TEXT for m in byron.g.alternative({'d', 'a', 'c', 'b'}).ALTERNATIVES])"
    )
    outputs = {
        subprocess.run(
            [sys.executable, '-c', code],
            env=os.environ | {'PYTHONHASHSEED': seed},
            capture_output=True,
            encoding='utf-8',
            check=True,
        ).stdout.splitlines()[-1]  # after the welcome of 'import byron'
        for seed in ('1', '2', '3')
    }
    assert outputs == {"['a', 'b', 'c', 'd']"}


def test_mixed_pool_becomes_a_frame_bunch() -> None:
    frame = byron.g.sequence(['mx'])
    mixed = byron.g.bunch(['my', frame], size=(1, 4))
    assert issubclass(mixed, FrameBunch)
    assert issubclass(byron.g.bunch(['mz', 'mw'], size=(1, 4)), MacroBunch)
    byron.rrandom.seed(42)
    assert random_individual(top_frame=byron.g.sequence([mixed]))


def test_as_frame_upscales_a_macro_once() -> None:
    macro = byron.g.macro('ua1')
    frame = byron.g.as_frame(macro)
    assert issubclass(frame, FrameSequence) and frame.SEQUENCE == (macro,)
    assert byron.g.as_frame(macro) is frame
    assert byron.g.as_frame(frame) is frame


class _Stop(Exception):
    pass


@pytest.mark.paranoia
@patch('byron.ea.simple_ea.Checkpointer')
@patch('byron.ea.simple_ea.syntax_warning_hint', return_value=True)
def test_ea_hints_and_casts_a_macro_top_frame(mock_hint: MagicMock, mock_checkpointer: MagicMock) -> None:
    mock_checkpointer.return_value.start.side_effect = _Stop
    with pytest.raises(_Stop):
        byron.ea.simple_ea(byron.g.macro('ea1'), evaluator=None)
    assert mock_hint.call_count == 1
    assert isinstance(mock_hint.call_args.args[0], str)  # a hint, not its wording
    top_frame = mock_checkpointer.return_value.start.call_args.args[0]
    assert issubclass(top_frame, FrameSequence)
