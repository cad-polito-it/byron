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


@pytest.fixture(autouse=True)
def seeded() -> None:
    """The picks are random: every test starts from the same seed."""
    byron.rrandom.seed(42)


def make_operators(*names: str) -> list[Callable]:
    """Fake operators, with fresh statistics."""
    operators = list()
    for name in names:

        def operator() -> None:
            pass

        operator.__name__ = operator.__qualname__ = name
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
    # equal operators have equal probabilities, and the pending calls of the
    # generation lower them: no operator takes all the picks
    assert picker._weights([0, 1, 2]) == pytest.approx({0: 1 / 3, 1: 1 / 3, 2: 1 / 3})
    assert max(Counter(generation(picker, outcomes, 30)).values()) < 20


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


def test_the_probabilities_follow_the_bandit() -> None:
    operators = make_operators('a', 'b', 'c')
    outcomes = {'a': FAILURE, 'b': SUCCESS, 'c': NEUTRAL}
    picker = OperatorPicker(operators)
    for _ in range(20):
        generation(picker, outcomes, 6)
    weights = picker._weights([0, 1, 2])
    assert sum(weights.values()) == pytest.approx(1)
    assert weights[1] > weights[2] > weights[0] > 0
    # a lower temperature concentrates them on the best operator
    cold = OperatorPicker(operators, temperature=0.02)
    cold.from_json(picker.to_json())
    assert cold._weights([0, 1, 2])[1] > weights[1]


def test_the_picks_are_seeded() -> None:
    outcomes = {'a': FAILURE, 'b': SUCCESS, 'c': NEUTRAL}
    runs = list()
    for _ in range(2):
        byron.rrandom.seed(7)
        picker = OperatorPicker(make_operators('a', 'b', 'c'))
        runs.append([generation(picker, outcomes, 6) for _ in range(10)])
    assert runs[0] == runs[1]


def test_no_choice_draws_no_random_number() -> None:
    picker = OperatorPicker(make_operators('a'))
    state = byron.rrandom.state
    for _ in range(5):
        picker.pick()
    assert byron.rrandom.state == state


def _outage_picker(operators: list[Callable]) -> OperatorPicker:
    """A picker where a and b work, c never does, then a and b abort in bulk."""
    picker = OperatorPicker(
        operators,
        max_consecutive_aborts=100,
        max_abort_rate=1.0,
        global_window=4,
        global_min_samples=4,
        global_max_abort_rate=0.75,
    )
    generation(picker, {'a': SUCCESS, 'b': FAILURE, 'c': ABORT}, 6)
    for _ in range(6):
        generation(picker, {'a': SUCCESS, 'b': FAILURE, 'c': ABORT}, 6)
    return picker


def test_an_outage_flattens_the_working_operators() -> None:
    operators = make_operators('a', 'b', 'c')
    picker = _outage_picker(operators)
    assert picker._flatten == 0
    before = picker._weights([0, 1, 2])
    assert before[0] > before[1]
    steps = list()
    for _ in range(60):
        call(picker.pick(), ABORT)
        steps.append(picker._flatten)
    picker.update()
    # it grows by a small step at each pick of the outage, up to 1
    grown = [x for x in steps if x > 0]
    assert grown[:3] == pytest.approx([0.02, 0.04, 0.06])
    assert steps == sorted(steps) and steps[-1] == 1.0
    after = picker._weights([0, 1])
    assert after[0] == pytest.approx(after[1])
    # the mass of the working operators is kept; the others are untouched
    flat = picker._weights([0, 1, 2])
    picker._flatten = 0.0
    plain = picker._weights([0, 1, 2])
    assert flat[2] == pytest.approx(plain[2])
    assert flat[0] + flat[1] == pytest.approx(plain[0] + plain[1])
    assert sum(flat.values()) == pytest.approx(1)


def test_the_flattening_stops_with_the_outage() -> None:
    operators = make_operators('a', 'b', 'c')
    picker = _outage_picker(operators)
    for _ in range(10):
        call(picker.pick(), ABORT)
    picker.update()
    assert picker._flatten > 0
    # the window of 4 calls is refilled by calls that work
    for _ in range(8):
        call(picker.pick(), NEUTRAL)
    picker.pick()
    assert picker._flatten == 0


def test_aborts_in_a_row_quarantine_an_operator() -> None:
    operators = make_operators('a', 'b')
    picker = OperatorPicker(operators, max_consecutive_aborts=2, cooldown_steps=10)
    outcomes = {'a': ABORT, 'b': NEUTRAL}
    names = generation(picker, outcomes, 12)
    # a is tried until its second abort in a row, then only b is called
    assert Counter(names)['a'] == 2
    assert names[names.index('a') + 1 :].count('a') == 1
    state = picker.to_json()['arms'][f'{__name__}.a']
    assert (state['n'], state['s'], state['hist'], state['strike']) == (0.0, 0.0, [0.0, 0.0, 0.0], 1)


def test_a_high_abort_rate_quarantines_an_operator() -> None:
    operators = make_operators('a', 'b')
    picker = OperatorPicker(
        operators, max_consecutive_aborts=100, abort_window=4, min_abort_samples=4, max_abort_rate=0.5
    )
    # one update per call: within one update the order of the calls is lost
    for _ in range(3):
        call(operators[0], ABORT)
        picker.update()
    assert picker.to_json()['arms'][f'{__name__}.a']['strike'] == 0  # fewer than 4 samples
    call(operators[0], ABORT)
    picker.update()
    assert picker.to_json()['arms'][f'{__name__}.a']['strike'] == 1  # 4 aborts in the last 4


def test_an_operator_that_has_given_offspring_is_never_quarantined() -> None:
    operators = make_operators('a', 'b')
    picker = OperatorPicker(operators, max_consecutive_aborts=2, abort_window=4, min_abort_samples=4)
    call(operators[0], NEUTRAL)
    picker.update()
    # many more aborts, in a row and in a window, than the breaker allows
    for _ in range(20):
        call(operators[0], ABORT)
        picker.update()
    state = picker.to_json()['arms'][f'{__name__}.a']
    assert (state['strike'], state['until']) == (0, 0)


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
        cooldowns.append(state['arms'][f'{__name__}.a']['until'] - state['t'])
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
    with caplog.at_level(logging.INFO, logger='byron'):
        names = generation(picker, {'a': ABORT, 'b': ABORT}, 8)
    assert names[-4:] == ['b'] * 4
    assert picker._distribution() == {1: 1.0}
    # reported at 3 of 4, then at 4 of 4, i.e., above the second level
    assert sum('calls aborted' in r.getMessage() for r in caplog.records) == 2


def test_outages_are_reported_at_info_at_rising_levels(caplog: pytest.LogCaptureFixture) -> None:
    operators = make_operators('a')
    picker = OperatorPicker(operators, global_window=20, global_min_samples=20, global_max_abort_rate=0.75)
    generation(picker, {'a': NEUTRAL}, 1)

    def _levels(outcome: str, calls: int) -> list[int]:
        """The levels of the outage records of some calls."""
        caplog.clear()
        for _ in range(calls):
            call(picker.pick(), outcome)
        picker.pick()
        return [r.levelno for r in caplog.records if 'calls aborted' in r.getMessage()]

    with caplog.at_level(logging.DEBUG, logger='byron'):
        _levels(NEUTRAL, 20)
        # 0.75 the first time, 0.9375 the second
        assert _levels(ABORT, 15) == [logging.INFO]
        assert _levels(NEUTRAL, 20) == []
        assert _levels(ABORT, 15) == [logging.DEBUG]
        assert _levels(ABORT, 4) == [logging.INFO]
        # 20 of 20 reaches the third level, 0.984, within the same outage
        assert _levels(ABORT, 5) == [logging.INFO]
        assert _levels(ABORT, 5) == []


def test_operators_that_never_apply_are_no_outage(caplog: pytest.LogCaptureFixture) -> None:
    operators = make_operators('a', 'b', 'c', 'd')
    picker = OperatorPicker(operators, global_window=4, global_min_samples=4, global_max_abort_rate=0.75)
    with caplog.at_level(logging.INFO, logger='byron'):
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
    assert state['arms'][f'{__name__}.a']['hist'][2] == pytest.approx(state['arms'][f'{__name__}.a']['n'])


def test_state_round_trip() -> None:
    operators = make_operators('a', 'b')
    picker = OperatorPicker(operators, max_consecutive_aborts=1)
    generation(picker, {'a': ABORT, 'b': SUCCESS}, 3)
    picker.pick()
    copy = OperatorPicker(operators, max_consecutive_aborts=1)
    copy.from_json(json.loads(json.dumps(picker.to_json())))
    assert copy.to_json() == picker.to_json()
    # a state without the flattening, saved by an older version, loads
    old = picker.to_json()
    del old['flatten']
    copy.from_json(old)
    assert copy.to_json()['flatten'] == 0.0
    # an operator not in the checkpoint starts fresh
    more = OperatorPicker([*operators, *make_operators('c')])
    more.from_json(picker.to_json())
    assert more.to_json()['arms'][f'{__name__}.c']['tries'] == 0


@pytest.mark.paranoia
def test_invalid_arguments() -> None:
    operators = make_operators('a')
    with pytest.raises(AssertionError, match='invalid gamma'):
        OperatorPicker(operators, gamma=0)
    with pytest.raises(AssertionError, match='invalid temperature'):
        OperatorPicker(operators, temperature=0)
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
    def ones(phenotype: str) -> float:
        return float(phenotype.count('1'))

    top_frame = byron.g.sequence([byron.g.macro('{v}', v=byron.g.array_parameter('01', 16))])
    byron.rrandom.seed(42)
    byron.ea.simple_ea(
        top_frame,
        byron.evaluator.PythonEvaluator(ones, strip_phenotypes=True),
        operators=[byron.op.random_individual, byron.op.parameter_mutation_array, never],
        checkpoint_file=None,
        parameters={'max_generation': 10},
    )
    # 200 calls that work (lambda_ does not count the aborts): those of `never`,
    # three in a row, then a probe per release, are redrawn
    assert 3 <= never.stats.calls <= 6
    assert never.stats.aborts == never.stats.calls
    assert byron.op.parameter_mutation_array.stats.offspring == 200


def test_the_distribution_needs_no_draw() -> None:
    """One entry, with probability 1, is a pick with no random number."""
    operators = make_operators('a', 'b', 'c')
    picker = OperatorPicker(operators)
    # nothing tried yet: the first
    assert picker._distribution() == {0: 1.0}
    state = byron.rrandom.state
    assert picker.pick() is operators[0]
    assert byron.rrandom.state == state
    generation(picker, {'a': SUCCESS, 'b': FAILURE, 'c': NEUTRAL}, 3)
    distribution = picker._distribution()
    assert set(distribution) == {0, 1, 2}
    assert sum(distribution.values()) == pytest.approx(1)


def test_the_distribution_of_a_quarantine_and_of_a_fallback() -> None:
    operators = make_operators('a', 'b')
    picker = OperatorPicker(operators, max_consecutive_aborts=1, cooldown_steps=10, max_cooldown_steps=100)
    generation(picker, {'a': ABORT, 'b': NEUTRAL}, 2)
    # a is in quarantine, b is the only candidate
    assert picker._distribution() == {1: 1.0}
    fresh = make_operators('a', 'b')
    only_aborts = OperatorPicker(fresh, max_consecutive_aborts=1, cooldown_steps=10, max_cooldown_steps=100)
    for operator in fresh:
        call(operator, ABORT)
        only_aborts.update()
    # both in quarantine: the one released first is probed
    assert only_aborts._distribution() == {0: 1.0}


def test_the_table_shows_the_probabilities() -> None:
    operators = make_operators('a', 'b', 'c')
    picker = OperatorPicker(operators, max_consecutive_aborts=1)
    generation(picker, {'a': ABORT, 'b': SUCCESS, 'c': FAILURE}, 3)
    # a is in quarantine: by default it is left out
    table = picker.table()
    assert list(table.columns[0].cells) == ['b', 'c']
    probabilities = [float(c.rstrip('%')) for c in table.columns[1].cells]
    assert sum(probabilities) == pytest.approx(100, abs=0.2)
    assert probabilities[0] > probabilities[1] > 0
    assert [r.style for r in table.rows] == [None, None]
    # with `inactive`, a is shown: no probability, no index, a dimmed row
    table = picker.table(inactive=True)
    assert list(table.columns[0].cells) == ['a', 'b', 'c']
    probabilities = [float(c.rstrip('%')) for c in table.columns[1].cells]
    assert (probabilities[0], list(table.columns[2].cells)[0]) == (0.0, '–')
    assert [r.style for r in table.rows] == ['dim', None, None]


def test_the_arguments_are_saved_and_restored() -> None:
    operators = make_operators('a', 'b')
    init = {'temperature': 0.5, 'fallback_arm': operators[1]}
    saved = json.loads(json.dumps(OperatorPicker.init_to_json(init)))
    assert saved == {'temperature': 0.5, 'fallback_arm': f'{__name__}.b'}
    assert OperatorPicker.init_to_json(None) == {}
    assert OperatorPicker.init_from_json(operators, saved) == init
    # an operator that vanished is not a fallback anymore
    assert OperatorPicker.init_from_json(operators[:1], saved) == {'temperature': 0.5}
    picker = OperatorPicker(operators, **init)
    generation(picker, {'a': SUCCESS, 'b': FAILURE}, 4)
    copy = OperatorPicker.from_saved(operators, saved, json.loads(json.dumps(picker.to_json())))
    assert copy.to_json() == picker.to_json()
    assert copy._temperature == 0.5 and copy._fallback == 1


def test_operators_with_the_same_name_keep_their_own_state() -> None:
    """Regression test for M8: the state was keyed by `__name__`."""
    operators = make_operators('a', 'a')
    operators[1].__module__ = 'user_script'
    picker = OperatorPicker(operators, fallback_arm=operators[0], max_consecutive_aborts=1)
    call(operators[0], SUCCESS)
    call(operators[1], ABORT)
    picker.update()
    state = json.loads(json.dumps(picker.to_json()))
    assert [arm['strike'] for arm in state['arms'].values()] == [0, 1]
    saved = OperatorPicker.init_to_json({'fallback_arm': operators[0]})
    copy = OperatorPicker.from_saved(operators, saved, state)
    assert copy.to_json() == picker.to_json()
    assert copy._fallback == 0


def test_a_state_keyed_by_plain_names_loads() -> None:
    """The checkpoints saved before the fix of M8 are still valid."""
    operators = make_operators('a', 'b')
    picker = OperatorPicker(operators, fallback_arm=operators[1])
    generation(picker, {'a': SUCCESS, 'b': FAILURE}, 4)
    picker.pick()
    state = picker.to_json()
    old = state | {
        'last': state['last'].rsplit('.', 1)[-1],
        'arms': {key.rsplit('.', 1)[-1]: arm for key, arm in state['arms'].items()},
    }
    copy = OperatorPicker.from_saved(operators, {'fallback_arm': 'b'}, old)
    assert copy.to_json() == state
    assert copy._fallback == 1
