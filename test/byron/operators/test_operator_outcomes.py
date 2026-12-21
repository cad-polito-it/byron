# This file is part of Byron v0.8 <https://pypi.org/project/byron/>
# Copyright (c) 2023-26 Giovanni Squillero and Alberto Tonda
# SPDX-License-Identifier: Apache-2.0

"""The outcome of a call of a genetic operator: abort, success or failure.

A call aborts if the operator cannot be activated, or if no valid offspring
is left, an offspring equal to a parent counting as invalid. It succeeds if
at least one offspring is better than all the parents, and fails if all the
offspring are worse than all the parents; initializers never succeed nor
fail.
"""

import pytest
from conftest import reset_operator_statistics

import byron
from byron.classes.individual import Individual
from byron.fitness import make_fitness
from byron.global_symbols import paranoia_mode
from byron.operators.initializers import generate_individual, random_individual
from byron.operators.mutations import generic_parameter_mutation


@pytest.fixture(scope='module')
def top_frame() -> type:
    """Two macros with many values, so that random individuals differ."""
    value = byron.f.integer_parameter(0, 1_000_000)
    return byron.f.sequence([byron.f.macro('a {v}', v=value), byron.f.macro('b {v}', v=value)])


@pytest.fixture
def parents(top_frame: type) -> list[Individual]:
    """Two parents with fitness 10 and 0."""
    byron.rrandom.seed(42)
    parents = [generate_individual(top_frame=top_frame) for _ in range(2)]
    parents[0].fitness, parents[1].fitness = make_fitness(10.0), make_fitness(0.0)
    return parents


def _make_brood(size: int) -> object:
    """A crossover that gives `size` new random individuals."""

    @byron.genetic_operator(num_parents=2)
    def brood(parent1: Individual, parent2: Individual, strength: float = 1.0) -> list[Individual]:
        return [generate_individual(top_frame=parent1.top_frame) for _ in range(size)]

    return brood


def test_an_offspring_equal_to_a_parent_aborts(parents: list[Individual]) -> None:
    @byron.genetic_operator(num_parents=2)
    def copy_second(parent1: Individual, parent2: Individual, strength: float = 1.0) -> list[Individual]:
        return [parent2.clone]

    assert copy_second(*parents) == []
    assert copy_second.stats.aborts == 1


def test_a_mutation_that_changes_nothing_aborts(parents: list[Individual], monkeypatch: pytest.MonkeyPatch) -> None:
    # every parameter keeps its value
    for parameter in parents[0].parameters:
        monkeypatch.setattr(type(parameter), 'mutate', lambda self, strength=1.0: None)
    reset_operator_statistics()
    assert generic_parameter_mutation(parents[0], strength=0.5) == []
    assert generic_parameter_mutation.stats.aborts == 1


@pytest.mark.parametrize(
    ('values', 'successes', 'failures'),
    [
        ((11.0, -1.0), 1, 0),  # one above both parents: a success, once
        ((11.0, 12.0), 1, 0),  # two above both parents: still one success
        ((-1.0, -2.0), 0, 1),  # all below both parents: a failure
        ((-1.0, 5.0), 0, 0),  # one between the parents: neither
        ((5.0, 5.0), 0, 0),
    ],
)
def test_success_and_failure_are_counted_per_call(
    values: tuple[float, ...], successes: int, failures: int, parents: list[Individual]
) -> None:
    brood = _make_brood(len(values))
    offspring = brood(*parents)
    assert len(offspring) == len(values)
    for child, value in zip(offspring, values, strict=True):
        child.fitness = make_fitness(value)
    assert (brood.stats.successes, brood.stats.failures) == (successes, failures)


def test_a_failure_waits_for_every_offspring(parents: list[Individual]) -> None:
    brood = _make_brood(2)
    first, second = brood(*parents)
    first.fitness = make_fitness(-1.0)
    assert brood.stats.failures == 0
    second.fitness = make_fitness(-2.0)
    assert brood.stats.failures == 1


def test_initializers_never_succeed_nor_fail(top_frame: type) -> None:
    reset_operator_statistics()
    byron.rrandom.seed(42)
    for value in (-1e9, 0.0, 1e9):
        (individual,) = random_individual(top_frame=top_frame)
        individual.fitness = make_fitness(value)
    assert (random_individual.stats.successes, random_individual.stats.failures) == (0, 0)


@pytest.mark.skipif(not paranoia_mode, reason="paranoia checks are disabled")
def test_strength_zero_is_a_paranoia_error(parents: list[Individual]) -> None:
    with pytest.raises(AssertionError, match="expected a positive strength"):
        generic_parameter_mutation(parents[0], strength=0.0)
