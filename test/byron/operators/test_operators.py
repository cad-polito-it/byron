###################################|###|####################################
#   _____                          |   |                                   #
#  |  __ \--.--.----.-----.-----.  |===|  This file is part of Byron, an   #
#  |  __ <  |  |   _|  _  |     |  |___|  evolutionary source-code fuzzer. #
#  |____/ ___  |__| |_____|__|__|   ).(   Version 0.8a1 "Don Juan"         #
#        |_____|                    \|/                                    #
#################################### ' #####################################

# Copyright 2023-26 Giovanni Squillero and Alberto Tonda
#
# Licensed under the Apache License, Version 2.0 (the "License");
# you may not use this file except in compliance with the License.
# You may obtain a copy of the License at:
#
#     http://www.apache.org/licenses/LICENSE-2.0
#
# Unless required by applicable law or agreed to in writing, software
# distributed under the License is distributed on an "AS IS" BASIS, WITHOUT
# WARRANTIES OR CONDITIONS OF ANY KIND, either express or implied.
#
# See the License for the specific language governing permissions and
# limitations under the License.

# =[ HISTORY ]===============================================================
# v1 / December 2026 / Claude (Anthropic)

"""Contract tests for the built-in genetic operators.

Every operator discovered by `byron.sys.get_operators()` is run on a small
grammar without structural references (crossovers with references are
covered by the known-bugs tests, see C1). The offspring must be valid and
consistent, and the parents must be left untouched.
"""

from collections.abc import Callable

import networkx as nx
import pytest

import byron
from byron.classes.individual import Individual
from byron.operators.initializers import random_individual
from byron.user_messages import ByronOperatorFailure

NUM_PARENTS = 6
NUM_CALLS = 10

OPERATORS = byron.sys.get_operators()
MUTATIONS = [op for op in OPERATORS if op.num_parents == 1]
CROSSOVERS = [op for op in OPERATORS if op.num_parents == 2]


def _operator_id(op: Callable) -> str:
    """Names a parametrized test after the operator."""
    return op.__name__


def phenotype(individual: Individual) -> str:
    """Returns the phenotype without the header, which holds a timestamp."""
    return individual.dump().split('\n', 1)[1]


def check_consistency(individual: Individual, top_frame: type) -> None:
    """Asserts that an individual is valid and structurally sound."""
    assert individual.valid
    assert individual.run_paranoia_checks()
    assert individual.top_frame == top_frame
    assert nx.is_arborescence(individual.structure_tree)


@pytest.fixture(scope='module')
def top_frame() -> type:
    """A bunch of macros using integer, array and choice parameters."""
    integer = byron.f.macro('int {v}', v=byron.f.integer_parameter(0, 256))
    array = byron.f.macro('bits {v}', v=byron.f.array_parameter('01', 8))
    choice = byron.f.macro('op {v}', v=byron.f.choice_parameter(['add', 'sub', 'mul']))
    return byron.f.sequence([byron.f.bunch([integer, array, choice], size=(3, 10))])


@pytest.fixture
def parents(top_frame: type) -> list[Individual]:
    """A few random individuals, generated with a fixed seed."""
    byron.rrandom.seed(42)
    # `top_frame=` must be a keyword, see known bug M9
    return [random_individual(top_frame=top_frame)[0] for _ in range(NUM_PARENTS)]


def test_operators_are_registered() -> None:
    assert any(op.num_parents is None for op in OPERATORS)
    assert MUTATIONS
    assert CROSSOVERS
    assert all(byron.registry.get_byron_type(op) == byron.global_symbols.GENETIC_OPERATOR for op in OPERATORS)


def test_random_individual(top_frame: type) -> None:
    byron.rrandom.seed(42)
    offspring = random_individual(top_frame=top_frame)
    assert len(offspring) == 1
    check_consistency(offspring[0], top_frame)
    assert offspring[0].lineage.operator == random_individual
    assert not offspring[0].finalized


@pytest.mark.parametrize('mutation', MUTATIONS, ids=_operator_id)
def test_mutation(mutation: Callable, top_frame: type, parents: list[Individual]) -> None:
    before = [phenotype(p) for p in parents]
    successes = 0
    for k in range(NUM_CALLS):
        parent = parents[k % NUM_PARENTS]
        offspring = mutation(parent, strength=0.5)
        assert isinstance(offspring, list)
        for child in offspring:
            check_consistency(child, top_frame)
            assert child is not parent
            assert child.id != parent.id
            assert child.lineage.operator == mutation
            assert [p.id for p in child.lineage.parents] == [parent.id]
        successes += bool(offspring)
    assert successes > 0, f"{mutation.__name__} never produced an offspring"
    assert [phenotype(p) for p in parents] == before, "a parent was modified"


@pytest.mark.parametrize('crossover', CROSSOVERS, ids=_operator_id)
def test_crossover(crossover: Callable, top_frame: type, parents: list[Individual]) -> None:
    before = [phenotype(p) for p in parents]
    successes = 0
    for k in range(NUM_CALLS):
        parent1, parent2 = parents[k % NUM_PARENTS], parents[(k + 1) % NUM_PARENTS]
        offspring = crossover(parent1, parent2)
        assert isinstance(offspring, list)
        for child in offspring:
            check_consistency(child, top_frame)
            assert child.id not in (parent1.id, parent2.id)
            assert child.lineage.operator == crossover
            assert [p.id for p in child.lineage.parents] == [parent1.id, parent2.id]
        successes += bool(offspring)
    assert successes > 0, f"{crossover.__name__} never produced an offspring"
    assert [phenotype(p) for p in parents] == before, "a parent was modified"


def test_operator_statistics(parents: list[Individual]) -> None:
    mutation = byron.operators.mutations.generic_parameter_mutation
    calls, offspring, aborts = mutation.stats.calls, mutation.stats.offspring, mutation.stats.aborts
    results = [mutation(p, strength=0.5) for p in parents]
    assert mutation.stats.calls == calls + len(parents)
    assert mutation.stats.offspring == offspring + sum(len(r) for r in results)
    assert mutation.stats.aborts == aborts + sum(not r for r in results)


@pytest.mark.parametrize('outcome', ['failure', 'none', 'empty'])
def test_operator_abort(outcome: str, parents: list[Individual]) -> None:
    @byron.genetic_operator(num_parents=1)
    def aborting_mutation(parent: Individual, strength: float = 1.0) -> list[Individual] | None:
        """Aborts in one of the three ways an operator can."""
        if outcome == 'failure':
            raise ByronOperatorFailure
        return None if outcome == 'none' else []

    assert aborting_mutation(parents[0], strength=1.0) == []
    assert aborting_mutation.stats.calls == 1
    assert aborting_mutation.stats.aborts == 1
    assert aborting_mutation.stats.offspring == 0


def test_invalid_offspring_are_dropped(parents: list[Individual]) -> None:
    @byron.genetic_operator(num_parents=1)
    def invalid_mutation(parent: Individual, strength: float = 1.0) -> list[Individual]:
        """Returns a clone with a parameter set to an invalid value."""
        child = parent.clone
        next(p for p in child.parameters if isinstance(p.value, int))._value = -1
        return [child]

    assert invalid_mutation(parents[0], strength=1.0) == []
    assert invalid_mutation.stats.aborts == 1
