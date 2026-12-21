# This file is part of Byron v0.8 <https://pypi.org/project/byron/>
# Copyright (c) 2023-26 Giovanni Squillero and Alberto Tonda
# SPDX-License-Identifier: Apache-2.0

"""Tests for `ParameterPicker`, the parameters of `simple_ea`."""

import json

import pytest

from byron.ea.parameter_picker import ParameterPicker


def values(picker: ParameterPicker) -> tuple:
    return picker.mu(), picker.lambda_(), picker.strength(), picker.tournament_size()


def test_defaults() -> None:
    assert values(ParameterPicker()) == (10, 20, 0.8, 2)


def test_values_are_constant() -> None:
    picker = ParameterPicker(mu=30, lambda_=5, strength=0.5, tournament_size=2.5)
    picker.update(None)  # a no-op in this version
    assert values(picker) == (30, 5, 0.5, 2.5)


def test_state_round_trip() -> None:
    picker = ParameterPicker(mu=3)
    restored = ParameterPicker()
    restored.from_json(json.loads(json.dumps(picker.to_json())))
    assert values(restored) == (3, 20, 0.8, 2)
    # a partial state keeps the other values
    restored.from_json({'lambda_': 7})
    assert values(restored) == (3, 7, 0.8, 2)


@pytest.mark.paranoia
@pytest.mark.parametrize(
    ('kwargs', 'message'),
    [
        ({'mu': 0}, 'invalid mu'),
        ({'lambda_': 2.5}, 'invalid lambda_'),
        ({'strength': 0}, 'invalid strength'),
        ({'strength': 1.5}, 'invalid strength'),
        ({'tournament_size': 0.5}, 'invalid tournament_size'),
    ],
)
def test_invalid_values(kwargs: dict, message: str) -> None:
    with pytest.raises(AssertionError, match=message):
        ParameterPicker(**kwargs)


@pytest.mark.paranoia
def test_unknown_parameters() -> None:
    with pytest.raises(AssertionError, match='unknown parameters'):
        ParameterPicker().from_json({'temperature': 0.85})
