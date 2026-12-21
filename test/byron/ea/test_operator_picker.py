# This file is part of Byron v0.8 <https://pypi.org/project/byron/>
# Copyright (c) 2023-26 Giovanni Squillero and Alberto Tonda
# SPDX-License-Identifier: Apache-2.0

"""Tests for `OperatorPicker`, the dynamic outcome bandit of `simple_ea`.

Most tests use fake operators: functions with a `stats` attribute, whose calls
are simulated by `call`, as the picker sees them only through the statistics.
"""

import json
import logging
from collections import Counter
from collections.abc import Callable

import pytest

import byron
from byron.classes.individual import Individual
from byron.ea.operator_picker import OperatorPicker
from byron.registry import Statistics

ABORT, FAILURE, NEUTRAL, SUCCESS = 'abort', 'failure', 'neutral', 'success'


def make_operators(*names: str) -> list[Callable]:
    """Fake operators, with fresh statistics."""
    operators = list()
    for name in names:

        def operator() -> None:
            pass

        operator.__name__ = name
        operator.stats = Statistics()
        operators.append(operator)
    return operators


def call(operator: Callable, outcome: str) -> None:
    """Simulates a call of an operator and, but for an abort, its result."""
    operator.stats.calls += 1
    if outcome == ABORT:
        operator.stats.aborts += 1
    else:
        operator.stats.offspring += 1
        operator.stats.successes += outcome == SUCCESS
        operator.stats.failures += outcome == FAILURE


def generation(picker: OperatorPicker, outcomes: dict[str, str], size: int) -> list[str]:
    """Picks and calls `size` operators, then updates the picker."""
    names = list()
    for _ in range(size):
        operator = picker.pick()
        call(operator, outcomes[operator.__name__])
        names.append(operator.__name__)
    picker.update()
    return names


def test_every_operator_is_tried_first() -> None:
    operators = make_operators('a', 'b', 'c')
    picker = OperatorPicker(operators)
    assert generation(picker, {'a': ABORT, 'b': NEUTRAL, 'c': SUCCESS}, 3) == ['a', 'b', 'c']


def test_pending_calls_spread_the_picks() -> None:
    """Within a generation, no outcome comes back, yet the picks differ."""
    picker = OperatorPicker(make_operators('a', 'b', 'c'))
    outcomes = {'a': NEUTRAL, 'b': NEUTRAL, 'c': NEUTRAL}
    generation(picker, outcomes, 3)
    assert Counter(generation(picker, outcomes, 6)) == {'a': 2, 'b': 2, 'c': 2}


def test_the_best_operator_is_preferred() -> None:
    picker = OperatorPicker(make_operators('a', 'b', 'c'))
    outcomes = {'a': FAILURE, 'b': SUCCESS, 'c': NEUTRAL}
    for _ in range(20):
        generation(picker, outcomes, 6)
    picks = Counter(generation(picker, outcomes, 30))
    assert picks['b'] > picks['c'] > picks['a']


def test_old_outcomes_are_forgotten() -> None:
    picker = OperatorPicker(make_operators('a', 'b'), gamma=0.8)
    for _ in range(20):
        generation(picker, {'a': SUCCESS, 'b': FAILURE}, 4)
    for _ in range(10):
        generation(picker, {'a': FAILURE, 'b': SUCCESS}, 4)
    picks = Counter(generation(picker, {'a': FAILURE, 'b': SUCCESS}, 20))
    assert picks['b'] > picks['a']


def test_aborts_in_a_row_quarantine_an_operator() -> None:
    operators = make_operators('a', 'b')
    picker = OperatorPicker(operators, max_consecutive_aborts=2, cooldown_steps=10)
    outcomes = {'a': SUCCESS, 'b': NEUTRAL}
    generation(picker, outcomes, 4)
    assert picker.to_json()['arms']['a']['n'] > 0
    outcomes['a'] = ABORT
    names = generation(picker, outcomes, 12)
    # a is tried until its second abort in a row, then only b is called
    assert Counter(names)['a'] == 2
    assert names[names.index('a') + 1 :].count('a') == 1
    state = picker.to_json()['arms']['a']
    assert (state['n'], state['s'], state['hist'], state['strike']) == (0.0, 0.0, [0.0, 0.0, 0.0], 1)


def test_a_high_abort_rate_quarantines_an_operator() -> None:
    operators = make_operators('a', 'b')
    picker = OperatorPicker(
        operators, max_consecutive_aborts=100, abort_window=4, min_abort_samples=4, max_abort_rate=0.5
    )
    # one update per call: within one update the order of the calls is lost
    for outcome in [NEUTRAL, ABORT, NEUTRAL, ABORT]:
        call(operators[0], outcome)
        picker.update()
    assert picker.to_json()['arms']['a']['strike'] == 0  # 2 aborts in the last 4
    call(operators[0], ABORT)
    picker.update()
    assert picker.to_json()['arms']['a']['strike'] == 1  # 3 aborts in the last 4


def test_the_quarantine_grows_up_to_a_cap() -> None:
    operators = make_operators('a')
    picker = OperatorPicker(
        operators, max_consecutive_aborts=1, cooldown_steps=2, backoff_multiplier=2, max_cooldown_steps=5
    )
    cooldowns = list()
    for _ in range(4):
        call(operators[0], ABORT)
        picker.update()
        state = picker.to_json()
        cooldowns.append(state['arms']['a']['until'] - state['t'])
    assert cooldowns == [2, 4, 5, 5]


def test_with_every_operator_quarantined_the_first_released_is_tried() -> None:
    operators = make_operators('a', 'b')
    picker = OperatorPicker(operators, max_consecutive_aborts=1, cooldown_steps=10, max_cooldown_steps=100)
    for outcome in [ABORT, ABORT]:
        call(operators[0], outcome)
        picker.update()
    call(operators[1], ABORT)
    picker.update()
    # a is out until 2 + 40, b until 3 + 10
    assert picker.pick() is operators[1]


def test_an_outage_routes_to_the_fallback(caplog: pytest.LogCaptureFixture) -> None:
    operators = make_operators('a', 'b')
    picker = OperatorPicker(
        operators,
        max_consecutive_aborts=100,
        max_abort_rate=1.0,
        global_window=4,
        global_min_samples=4,
        global_max_abort_rate=0.75,
        fallback_arm=operators[1],
    )
    # both give offspring, then a fails in bulk
    generation(picker, {'a': SUCCESS, 'b': FAILURE}, 4)
    with caplog.at_level(logging.WARNING, logger='byron'):
        names = generation(picker, {'a': ABORT, 'b': ABORT}, 8)
    assert names[-4:] == ['b'] * 4
    assert sum('calls aborted' in r.getMessage() for r in caplog.records) == 1


def test_operators_that_never_apply_are_no_outage(caplog: pytest.LogCaptureFixture) -> None:
    operators = make_operators('a', 'b', 'c', 'd')
    picker = OperatorPicker(operators, global_window=4, global_min_samples=4, global_max_abort_rate=0.75)
    with caplog.at_level(logging.WARNING, logger='byron'):
        for _ in range(5):
            generation(picker, {'a': ABORT, 'b': ABORT, 'c': ABORT, 'd': NEUTRAL}, 8)
    assert not any('calls aborted' in r.getMessage() for r in caplog.records)


def test_calls_outside_the_picker_count() -> None:
    operators = make_operators('a')
    picker = OperatorPicker(operators)
    call(operators[0], SUCCESS)
    call(operators[0], SUCCESS)
    picker.update()
    state = picker.to_json()
    assert state['t'] == 2
    assert state['arms']['a']['hist'][2] == pytest.approx(state['arms']['a']['n'])


def test_state_round_trip() -> None:
    operators = make_operators('a', 'b')
    picker = OperatorPicker(operators, max_consecutive_aborts=1)
    generation(picker, {'a': ABORT, 'b': SUCCESS}, 3)
    picker.pick()
    copy = OperatorPicker(operators, max_consecutive_aborts=1)
    copy.from_json(json.loads(json.dumps(picker.to_json())))
    assert copy.to_json() == picker.to_json()
    # an operator not in the checkpoint starts fresh
    more = OperatorPicker([*operators, *make_operators('c')])
    more.from_json(picker.to_json())
    assert more.to_json()['arms']['c']['tries'] == 0


@pytest.mark.paranoia
def test_invalid_arguments() -> None:
    operators = make_operators('a')
    with pytest.raises(AssertionError, match='invalid gamma'):
        OperatorPicker(operators, gamma=0)
    with pytest.raises(AssertionError, match='expected three values'):
        OperatorPicker(operators, utilities=(0, 1))
    with pytest.raises(AssertionError, match='expected one of the operators'):
        OperatorPicker(operators, fallback_arm=make_operators('b')[0])


def test_simple_ea_leaves_an_operator_that_always_aborts() -> None:
    """With real operators, one that never gives offspring is rarely called."""

    @byron.genetic_operator(num_parents=1)
    def never(parent: Individual, strength: float = 1.0) -> list[Individual]:
        return []

    @byron.fitness_function
    def ones(genotype: str) -> float:
        return float(genotype.count('1'))

    top_frame = byron.f.sequence([byron.f.macro('{v}', v=byron.f.array_parameter('01', 16))])
    byron.rrandom.seed(42)
    byron.ea.simple_ea(
        top_frame,
        byron.evaluator.PythonEvaluator(ones, strip_phenotypes=True),
        max_generation=10,
        operators=[byron.op.random_individual, byron.op.array_parameter_mutation, never],
        checkpoint_file=None,
    )
    # out of 200 calls: three aborts in a row, then a probe per release
    assert 3 <= never.stats.calls <= 6
    assert byron.op.array_parameter_mutation.stats.calls == 200 - never.stats.calls
