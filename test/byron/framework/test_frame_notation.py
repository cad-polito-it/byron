# This file is part of Byron v0.8 <https://pypi.org/project/byron/>
# Copyright (c) 2023-26 Giovanni Squillero and Alberto Tonda
# SPDX-License-Identifier: Apache-2.0

"""Tests of the math-like notation for frames: lists, tuples and `-` are
sequences, sets and `|` are alternatives."""

import os
import subprocess
import sys
from unittest.mock import MagicMock, patch

import pytest

import byron
from byron.classes.frame import FrameAlternative, FrameBunch, FrameSequence, MacroBunch
from byron.classes.selement import SElement
from byron.operators.initializers import random_individual


def test_chains_are_flat() -> None:
    a, b, c = byron.f.macro('na'), byron.f.macro('nb'), byron.f.macro('nc')
    alternative = a | b | c
    assert issubclass(alternative, FrameAlternative)
    assert alternative.ALTERNATIVES == (a, b, c)
    sequence = a - b - c
    assert issubclass(sequence, FrameSequence)
    assert sequence.SEQUENCE == (a, b, c)


def test_minus_binds_tighter_than_bar() -> None:
    a, b, c = byron.f.macro('pa'), byron.f.macro('pb'), byron.f.macro('pc')
    frame = a - b | c
    assert issubclass(frame, FrameAlternative)
    first, second = frame.ALTERNATIVES
    assert issubclass(first, FrameSequence) and first.SEQUENCE == (a, b)
    assert second is c


def test_explicit_and_named_frames_are_not_spliced() -> None:
    a, b, c = byron.f.macro('sa'), byron.f.macro('sb'), byron.f.macro('sc')
    explicit = byron.f.alternative([a, b])
    assert (explicit | c).ALTERNATIVES == (explicit, c)
    named = a | b
    named.baptize('notation_named_alternative')
    assert (named | c).ALTERNATIVES == (named, c)


def test_strings_and_containers_are_cast() -> None:
    a = byron.f.macro('ca')
    frame = 'cx' - a - ['cy', {'cz', 'cw'}]
    first, second, third, fourth = frame.SEQUENCE
    assert first.TEXT == 'cx' and second is a and third.TEXT == 'cy'
    assert issubclass(fourth, FrameAlternative)
    nested = byron.f.sequence(['ck', ('cl', 'cm'), {'cn', 'co'}])
    assert issubclass(nested.SEQUENCE[1], FrameSequence)
    assert issubclass(nested.SEQUENCE[2], FrameAlternative)


def test_unions_are_still_unions() -> None:
    # annotations such as `SElement | None` must keep working
    assert SElement | None == SElement | None
    with pytest.raises(TypeError):
        byron.f.macro('ua') - 1


def test_set_order_does_not_depend_on_the_hash_seed() -> None:
    code = (
        "import warnings; warnings.simplefilter('ignore');"
        "import byron;"
        "print([m.TEXT for m in byron.f.alternative({'d', 'a', 'c', 'b'}).ALTERNATIVES])"
    )
    outputs = {
        subprocess.run(
            [sys.executable, '-c', code],
            env=os.environ | {'PYTHONHASHSEED': seed},
            capture_output=True,
            text=True,
            check=True,
        ).stdout
        for seed in ('1', '2', '3')
    }
    assert outputs == {"['a', 'b', 'c', 'd']\n"}


def test_mixed_pool_becomes_a_frame_bunch() -> None:
    frame = byron.f.sequence(['mx'])
    mixed = byron.f.bunch(['my', frame], size=(1, 4))
    assert issubclass(mixed, FrameBunch)
    assert issubclass(byron.f.bunch(['mz', 'mw'], size=(1, 4)), MacroBunch)
    byron.rrandom.seed(42)
    assert random_individual(top_frame=byron.f.sequence([mixed]))


def test_as_frame_upscales_a_macro_once() -> None:
    macro = byron.f.macro('ua1')
    frame = byron.f.as_frame(macro)
    assert issubclass(frame, FrameSequence) and frame.SEQUENCE == (macro,)
    assert byron.f.as_frame(macro) is frame
    assert byron.f.as_frame(frame) is frame


class _Stop(Exception):
    pass


@pytest.mark.paranoia
@patch('byron.ea.simple_ea.Checkpointer')
@patch('byron.ea.simple_ea.syntax_warning_hint', return_value=True)
def test_ea_hints_and_casts_a_macro_top_frame(mock_hint: MagicMock, mock_checkpointer: MagicMock) -> None:
    mock_checkpointer.return_value.start.side_effect = _Stop
    with pytest.raises(_Stop):
        byron.ea.simple_ea(byron.f.macro('ea1'), evaluator=None)
    assert mock_hint.call_count == 1
    assert isinstance(mock_hint.call_args.args[0], str)  # a hint, not its wording
    top_frame = mock_checkpointer.return_value.start.call_args.args[0]
    assert issubclass(top_frame, FrameSequence)
