# This file is part of Byron v0.8 <https://pypi.org/project/byron/>
# Copyright (c) 2023-26 Giovanni Squillero and Alberto Tonda
# SPDX-License-Identifier: Apache-2.0

"""Tests for `ParameterPicker`, the parameters of `simple_ea`."""

import json

import pytest

from byron.ea.parameter_picker import ERA, ParameterPicker


def values(picker: ParameterPicker) -> tuple:
    return picker.mu, picker.lambda_, picker.strength, picker.tournament_size


def test_defaults() -> None:
    assert values(ParameterPicker()) == (10, 20, 0.5, 2)


def test_values_are_constant() -> None:
    picker = ParameterPicker(mu=30, lambda_=5, strength=0.5, tournament_size=2.5)
    picker.update(None)  # the values do not change in this version
    assert values(picker) == (30, 5, 0.5, 2.5)


def test_update_keeps_calls_aborts_and_successes() -> None:
    picker = ParameterPicker(lambda_=5)
    assert (picker.calls, picker.aborts, picker.successes) == (0, 0, 0)
    picker.update(None, calls=9, aborts=4, successes=1)
    assert (picker.calls, picker.aborts, picker.successes) == (9, 4, 1)
    # not part of the state
    assert set(picker.to_json()) == {'mu', 'lambda_', 'strength', 'tournament_size'}
    # the default, e.g., for generation 0
    picker.update(None)
    assert (picker.calls, picker.aborts, picker.successes) == (0, 0, 0)


def test_the_strength_follows_the_one_fifth_rule_over_an_era() -> None:
    picker = ParameterPicker(lambda_=10, strength=0.5)
    # the era is not full: nothing changes, however good the generations
    for _ in range(ERA - 1):
        picker.update(None, calls=10, successes=10)
        assert picker.strength == 0.5
    # full: 100% > 1/5
    picker.update(None, calls=10, successes=10)
    assert picker.strength == pytest.approx(0.5 * 1.05)
    # a sliding window: the good generations still in it keep the rate above
    # 1/5, so the strength grows until the era is mostly bad
    before = picker.strength
    picker.update(None, calls=10, successes=0)
    assert picker.strength > before
    for _ in range(ERA - 1):
        before = picker.strength
        picker.update(None, calls=10, successes=0)
    assert picker.strength < before
    # no calls, no evidence: the first generation is not counted
    picker = ParameterPicker(lambda_=10, strength=0.5)
    picker.update(None)
    for _ in range(ERA - 1):
        picker.update(None, calls=10, successes=10)
    assert picker.strength == 0.5


def test_the_rate_is_measured_over_the_era() -> None:
    picker = ParameterPicker(lambda_=10, strength=0.5)
    # exactly 1/5 over the era: the strength stays
    for i in range(ERA):
        picker.update(None, calls=10, successes=10 if i < ERA // 5 else 0)
    assert picker.strength == pytest.approx(0.5)
    # below 1/5
    picker.update(None, calls=10, successes=0)
    assert picker.strength == pytest.approx(0.5 / 1.05)


def test_the_strength_stays_within_its_limits() -> None:
    picker = ParameterPicker(lambda_=5, strength=0.99)
    for _ in range(ERA + 5):
        picker.update(None, calls=5, successes=5)
    assert picker.strength == 0.999
    picker = ParameterPicker(lambda_=5, strength=0.002)
    for _ in range(ERA + 20):
        picker.update(None, calls=5, successes=0)
    assert picker.strength == 0.001


def test_state_round_trip() -> None:
    picker = ParameterPicker(mu=3)
    restored = ParameterPicker()
    restored.from_json(json.loads(json.dumps(picker.to_json())))
    assert values(restored) == (3, 20, 0.5, 2)
    # a partial state keeps the other values
    restored.from_json({'lambda_': 7})
    assert values(restored) == (3, 7, 0.5, 2)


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
