# This file is part of Byron v0.8 <https://pypi.org/project/byron/>
# Copyright (c) 2023-26 Giovanni Squillero and Alberto Tonda
# SPDX-License-Identifier: Apache-2.0

"""Tests for `byron.classes.population`."""

# NOTE[GX]: Required for Python 3.13 compatibility (26-dec-2026)
from __future__ import annotations

from typing import Any

import pytest

import byron
from byron.classes.fitness import FitnessABC
from byron.classes.individual import Individual
from byron.classes.population import Population
from byron.classes.selement import SElement
from byron.operators.initializers import generate_individual


class MockFitness(FitnessABC):
    """A fitness that is a plain integer."""

    def __init__(self, value: int = 0) -> None:
        self.value = value

    def is_fitter(self, other: MockFitness) -> bool:
        return self.value > other.value

    def is_distinguishable(self, other: MockFitness) -> bool:
        return self.value != other.value


class MockSElement(SElement):
    """A frame with no grammar, the top frame of the mock populations."""


class MockLineage:
    """A lineage without operator and parents."""

    def __init__(self) -> None:
        self.operator = None
        self.parents = []


# Update the MockIndividual to use MockLineage
class MockIndividual(Individual):
    """An individual with a mock lineage and a given fitness."""

    def __init__(self, fitness: Any = None) -> None:  # MockFitness, ParetoFitness or None: the mocks mix them
        super().__init__(MockSElement)
        self._lineage = MockLineage()
        self.finalize()
        self.fitness = fitness if fitness is not None else MockFitness()


def test_individuals_with_and_without_fitness(mock_population: Population) -> None:
    evaluated, new = MockIndividual(MockFitness()), Individual(MockSElement)
    mock_population._individuals = [evaluated, new]
    assert mock_population.individuals_with_fitness == ((0, evaluated),)
    assert mock_population.individuals_without_fitness == ((1, new),)


@pytest.fixture
def mock_population() -> Population:
    return Population(MockSElement)


def test_population_initialization(mock_population: Population) -> None:
    assert isinstance(mock_population, Population)
    assert mock_population.top_frame == MockSElement


def test_individuals_access(mock_population: Population) -> None:
    mock_population._individuals = [MockIndividual(), MockIndividual()]
    assert len(mock_population.individuals) == 2
    assert all(isinstance(ind, MockIndividual) for ind in mock_population.individuals)


def test_extra_parameters(mock_population: Population) -> None:
    mock_population._population_extra_parameters = {'param': 'value'}
    assert mock_population.population_extra_parameters == {'param': 'value'}


def test_generation_property(mock_population: Population) -> None:
    mock_population.generation = 5
    assert mock_population.generation == 5


def test_iteration(mock_population: Population) -> None:
    mock_population._individuals = [MockIndividual(), MockIndividual()]
    for idx, (index, individual) in enumerate(mock_population):
        assert isinstance(individual, MockIndividual)


# def test_individuals_without_fitness(mock_population):
#     # Make sure MockFitness is used correctly
#     mock_population._individuals = [
#         MockIndividual(MockFitness()),
#         MockIndividual(MockFitness(1)),
#     ]
#     without_fitness = mock_population.individuals_without_fitness
#     assert (
#         len(without_fitness) == 1
#     )  # Update logic in Population class if necessary


# def test_individuals_with_fitness(mock_population):
#     # Ensure fitness objects are of the right type
#     mock_population._individuals = [
#         MockIndividual(MockFitness(1)),
#         MockIndividual(),
#     ]
#     with_fitness = mock_population.individuals_with_fitness
#     assert len(with_fitness) == 1


def test_entropy(mock_population: Population) -> None:
    """A mock individual is only node zero: two symbols, once each."""
    assert mock_population.entropy == 0 and mock_population.delta_entropies == []
    mock_population._individuals = [MockIndividual()]
    assert mock_population.entropy == pytest.approx(1)
    assert mock_population.delta_entropies == pytest.approx([1])


def test_entropy_measures_diversity() -> None:
    """Clones add no entropy, as they share all their symbols."""
    macro = byron.g.macro('int {v}', v=byron.g.integer_parameter(0, 256))
    top_frame = byron.g.sequence([macro, macro])
    byron.rrandom.seed(42)
    individual, stranger = (generate_individual(top_frame=top_frame) for _ in range(2))
    assert individual != stranger
    population = Population(top_frame)
    population += [individual]
    entropy = population.entropy
    population += [individual.clone for _ in range(9)]
    assert population.entropy == pytest.approx(entropy)
    assert population.delta_entropies == pytest.approx([0] * 10)
    population += [stranger]
    assert population.entropy > entropy
    deltas = population.delta_entropies
    assert deltas[-1] == pytest.approx(population.entropy - entropy)
    assert all(d < 0 for d in deltas[:-1])


def test_getitem_and_len(mock_population: Population) -> None:
    mock_population._individuals = [MockIndividual(), MockIndividual()]
    assert len(mock_population) == 2
    assert isinstance(mock_population[0], MockIndividual)


# def test_add_and_remove_individuals(mock_population):
#     individual = MockIndividual()
#     mock_population += [individual]
#     assert individual in mock_population._individuals
#     mock_population -= [individual]
#     assert individual not in mock_population._individuals


def test_string_representation(mock_population: Population) -> None:
    mock_population._individuals = [MockIndividual(), MockIndividual()]
    result_str = str(mock_population)
    assert 'Population' in result_str
    assert 'MockSElement' in result_str


# def test_individual_dump(mock_population):
#     individual = MockIndividual()
#     mock_population += [individual]
#     dump_str = mock_population.dump_individual(0)
#     assert isinstance(dump_str, str)

# def test_sort(mock_population):
#     ind1 = MockIndividual(fitness=2)
#     ind2 = MockIndividual(fitness=1)
#     mock_population += [ind1, ind2]
#     mock_population.sort()
#     assert (
#         mock_population._individuals[0].fitness
#         >= mock_population._individuals[1].fitness
#     )


# # def check_valid_types(
# #     obj, *valid_types: type, subclass: bool = False
# # ) -> bool:
# #     for valid in valid_types:
# #         if (not subclass and isinstance(obj, valid)) or (
# #             subclass and isinstance(obj, type) and issubclass(obj, valid)
# #         ):
# #             return True

# #     expected_types = " or ".join([f"{v.__name__}" for v in valid_types])
# #     actual_type = type(obj).__name__
# #     logger.error(
# #         f"TypeError: invalid type {actual_type} for {repr(obj)}:"
# #         + f" expected {expected_types}"
# #     )
# #     raise ByronError(PARANOIA_TYPE_ERROR)


if __name__ == '__main__':
    pytest.main()


class ParetoFitness(FitnessABC):
    """A pair of values, ordered by Pareto dominance: a partial order."""

    def __init__(self, a: int, b: int) -> None:
        self.a, self.b = a, b

    def is_fitter(self, other: FitnessABC) -> bool:
        return self.is_dominant(other)

    def is_dominant(self, other: FitnessABC) -> bool:
        assert isinstance(other, ParetoFitness)
        return self.a >= other.a and self.b >= other.b and (self.a, self.b) != (other.a, other.b)

    def is_distinguishable(self, other: FitnessABC) -> bool:
        assert isinstance(other, ParetoFitness)
        return (self.a, self.b) != (other.a, other.b)

    def __eq__(self, other: object) -> bool:
        assert isinstance(other, ParetoFitness)
        return (self.a, self.b) == (other.a, other.b)

    def __hash__(self) -> int:
        return hash((self.a, self.b))

    def __lt__(self, other: ParetoFitness) -> bool:
        return (self.a, self.b) < (other.a, other.b)


def test_sort_ends_with_mutually_non_dominated_fitnesses(mock_population: Population) -> None:
    """Known bug M12: incomparable fitnesses made `sort` loop forever."""
    pairs = [(1, 0), (0, 1), (0, 0), (2, 2), (3, 0)]
    mock_population._individuals = [MockIndividual(ParetoFitness(a, b)) for a, b in pairs]
    mock_population.sort()
    fitnesses = [i.fitness for i in mock_population.individuals]
    values = [(f.a, f.b) for f in fitnesses if isinstance(f, ParetoFitness)]
    assert sorted(values) == sorted(pairs)
    assert values[0] == (2, 2) or values[0] == (3, 0)  # the first front comes first
    assert values[-1] == (0, 0)  # dominated by everybody


# =[ Individuals with the same genotype ]=====================================


def ids(individuals: list[Individual]) -> list[int]:
    """The ids of the individuals, as twins are equal."""
    return [i.id for i in individuals]


def test_isub_removes_the_given_twin(mock_population: Population) -> None:
    """The individual itself goes, not the first one with its genotype."""
    first, second, third, absent = (MockIndividual() for _ in range(4))
    assert first == second == third == absent
    mock_population._individuals = [first, second, third]
    mock_population -= [second, absent]
    assert ids(mock_population.individuals) == ids([first, third])


def test_sort_keeps_the_twins(mock_population: Population) -> None:
    twins = [MockIndividual() for _ in range(4)]
    mock_population._individuals = list(twins)
    mock_population.sort()
    assert ids(mock_population.individuals) == ids(twins[::-1])  # the newer first


def test_isub_does_not_compare_the_individuals(mock_population: Population, monkeypatch: pytest.MonkeyPatch) -> None:
    """Known bug L5: each removal compared all the individuals before it."""
    calls = list()
    individuals = [MockIndividual() for _ in range(400)]
    mock_population._individuals = list(individuals)
    monkeypatch.setattr(Individual, '__eq__', lambda self, other: calls.append(other) or self is other)
    mock_population -= individuals[200:]
    assert not calls
    assert ids(mock_population.individuals) == ids(individuals[:200])
