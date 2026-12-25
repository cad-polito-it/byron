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
    assert set(picker.to_json()) == {'mu', 'lambda_', 'strength', 'tournament_size', 'max_generation'}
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


# =[ GREEK ALIASES ]==========================================================


@pytest.mark.parametrize('key', ['μ', 'µ'])  # the Greek letter, and the micro sign
def test_mu_alias(key: str) -> None:
    assert ParameterPicker.canonical({key: 5}) == {'mu': 5}
    picker = ParameterPicker()
    picker.from_json({key: 7})
    assert picker.mu == 7


def test_lambda_alias() -> None:
    assert ParameterPicker.canonical({'λ': 5}) == {'lambda_': 5}
    assert ParameterPicker.canonical({'lambda': 5}) == {'lambda_': 5}
    picker = ParameterPicker()
    picker.from_json({'λ': 9})
    assert picker.lambda_ == 9


def test_canonical_keeps_the_other_keys() -> None:
    data = {'strength': 0.3, 'tournament_size': 3, 'temperature': 1}
    assert ParameterPicker.canonical(data) == data
    assert ParameterPicker.canonical({}) == {}


@pytest.mark.parametrize('data', [{'mu': 3, 'μ': 4}, {'μ': 3, 'µ': 4}, {'lambda_': 3, 'λ': 4}, {'lambda': 3, 'λ': 4}])
def test_alias_given_twice(data: dict) -> None:
    with pytest.raises(TypeError, match='given twice'):
        ParameterPicker.canonical(data)


# =[ MAX GENERATION ]=========================================================


def test_max_generation_is_a_constant() -> None:
    picker = ParameterPicker(lambda_=10, max_generation=7)
    assert picker.max_generation == 7
    assert ParameterPicker().max_generation == 100
    assert ParameterPicker(max_generation=None).max_generation is None
    for _ in range(3 * ERA):
        picker.update(None, calls=10, aborts=0, successes=10)
    assert picker.max_generation == 7 and picker.to_json()['max_generation'] == 7


@pytest.mark.paranoia
@pytest.mark.parametrize('value', [-1, 2.5, '10'])
def test_invalid_max_generation(value: object) -> None:
    with pytest.raises(AssertionError, match='invalid max_generation'):
        ParameterPicker(max_generation=value)
