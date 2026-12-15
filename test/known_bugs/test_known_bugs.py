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
# v1 / December 2026 / Claude Code (CC)

"""Regression tests for the defects catalogued in `extras/known-bugs.md`.

Each test checks the correct behavior and is marked as a strict expected
failure that names the bug ID. When a bug is fixed, its test passes, pytest
reports it as XPASS(strict) and fails the run: remove the marker together
with the entry in `extras/known-bugs.md`.
"""

import numpy as np
import pytest
from conftest import reset_operator_statistics

import byron
from byron.classes.individual import Individual
from byron.classes.population import Population
from byron.ea.selection import top_k_tournament_selection, tournament_selection
from byron.fitness import make_fitness
from byron.fitness.basic import Vector
from byron.operators import crossovers
from byron.operators.initializers import random_individual

GENOME_LENGTH = 16


def known_bug(bug_id: str, raises: type[BaseException] | tuple[type[BaseException], ...] | None = None):
    """Marks a test as a strict expected failure caused by a known bug."""
    return pytest.mark.xfail(strict=True, raises=raises, reason=f"known bug {bug_id} (see extras/known-bugs.md)")


@byron.fitness_function
def onemax(genotype: str) -> float:
    """Counts the ones in the genotype."""
    return float(sum(b == '1' for b in genotype))


@pytest.fixture(scope='module')
def onemax_frame() -> type:
    """A single macro holding a binary string."""
    return byron.f.sequence([byron.f.macro('{v}', v=byron.f.array_parameter('01', GENOME_LENGTH))])


@pytest.fixture(scope='module')
def evaluator() -> byron.evaluator.PythonEvaluator:
    return byron.evaluator.PythonEvaluator(onemax, strip_phenotypes=True)


@pytest.fixture(scope='module')
def population(onemax_frame: type, evaluator: byron.evaluator.PythonEvaluator) -> Population:
    """An evaluated population of five individuals."""
    byron.rrandom.seed(42)
    return byron.ea.simple_ea(onemax_frame, evaluator, mu=5, lambda_=5, max_generation=2, target_fitness=16.0)


@pytest.fixture(scope='module')
def jumps() -> list[Individual]:
    """Random assembly-like programs with local jumps."""
    add = byron.f.macro('add {r}', r=byron.f.integer_parameter(0, 8))
    jmp = byron.f.macro('jmp {t}', t=byron.f.local_reference(backward=True, loop=False, forward=True))
    top_frame = byron.f.sequence([byron.f.bunch([add, jmp], size=(6, 20))])
    byron.rrandom.seed(3)
    return [random_individual(top_frame=top_frame)[0] for _ in range(10)]


@pytest.fixture(scope='module')
def procedures() -> list[Individual]:
    """Random programs made of procedures, each with local jumps."""
    add = byron.f.macro('add {r}', r=byron.f.integer_parameter(0, 8))
    jmp = byron.f.macro('jmp {t}', t=byron.f.local_reference(backward=True, loop=False, forward=True))
    procedure = byron.f.sequence([byron.f.bunch([add, jmp], size=(3, 8)), byron.f.macro('ret')])
    top_frame = byron.f.sequence([procedure, procedure, procedure])
    byron.rrandom.seed(3)
    return [random_individual(top_frame=top_frame)[0] for _ in range(10)]


# =[ Critical ]===============================================================


def test_c1_bunch_onepoint_crossover_with_references(jumps: list[Individual]) -> None:
    errors, offspring = [], []
    for k in range(20):
        try:
            offspring += crossovers.bunch_onepoint_crossover(jumps[k % 10], jumps[(k + 1) % 10])
        except Exception as error:  # anything but ByronOperatorFailure escapes
            errors.append(error)
    assert not errors
    assert offspring


def test_c1_subtree_crossover_with_references(procedures: list[Individual]) -> None:
    offspring = []
    for k in range(20):
        offspring += crossovers.subtree_crossover(procedures[k % 10], procedures[(k + 1) % 10])
    assert offspring
    assert all(i.valid for i in offspring)


def test_c2_simple_ea_without_target_fitness(onemax_frame: type, evaluator: byron.evaluator.PythonEvaluator) -> None:
    byron.rrandom.seed(42)
    population = byron.ea.simple_ea(onemax_frame, evaluator, mu=5, lambda_=5, max_generation=2)
    assert population.generation == 2


def test_c3_simple_ea_with_lifespan(onemax_frame: type, evaluator: byron.evaluator.PythonEvaluator) -> None:
    byron.rrandom.seed(42)
    byron.ea.simple_ea(onemax_frame, evaluator, mu=5, lambda_=10, max_generation=10, target_fitness=16.0, lifespan=1)


# =[ Medium ]=================================================================


def test_m1_numpy_fitness() -> None:
    assert make_fitness(np.int64(3)) == make_fitness(3)


def test_m1_string_fitness_is_rejected() -> None:
    with pytest.raises(TypeError):
        make_fitness('12')


@known_bug('M5')
def test_m5_array_parameter_with_separator() -> None:
    parameter = byron.f.array_parameter('01', 4, sep=' ')()
    assert parameter.is_correct('0 1 0 1')


@known_bug('M7', raises=TypeError)
def test_m7_topk_tournament_cost_function(onemax_frame: type, evaluator: byron.evaluator.PythonEvaluator) -> None:
    # An unreachable target, so that the selection actually runs
    byron.rrandom.seed(42)
    byron.ea.topk_tournament_ea(
        onemax_frame,
        evaluator,
        mu=5,
        lambda_=5,
        max_generation=2,
        target_fitness=99.0,
        tournament_cost_function=lambda individual: 0.0,
    )


@known_bug('M12')
def test_m12_consecutive_runs_are_reproducible(onemax_frame: type, evaluator: byron.evaluator.PythonEvaluator) -> None:
    # The first runs usually agree: the statistics drift with each run, and
    # how many runs it takes to diverge depends on the operators in the
    # library and on the random draws they make
    reset_operator_statistics()
    phenotypes = []
    for _ in range(6):
        byron.rrandom.seed(42)
        population = byron.ea.simple_ea(
            onemax_frame, evaluator, mu=5, lambda_=10, max_generation=10, target_fitness=16.0
        )
        phenotypes.append([i.dump() for i in population.individuals])
    assert all(p == phenotypes[0] for p in phenotypes)


# =[ Low ]====================================================================


@known_bug('L1')
def test_l1_top_k_selection_without_replacement(population: Population) -> None:
    for _ in range(20):
        winners = top_k_tournament_selection(population, tournament_size=5, max_selectable=5)
        assert len({id(w) for w in winners}) == len(winners)


@known_bug('L2', raises=TypeError)
def test_l2_fractional_tournament_size(population: Population) -> None:
    assert tournament_selection(population, tournament_size=1.5) in population.individuals


@known_bug('L9', raises=AttributeError)
def test_l9_fitness_paranoia_checks() -> None:
    assert make_fitness(1.0).run_paranoia_checks()


@known_bug('L10')
def test_l10_vector_multiplication() -> None:
    assert isinstance(Vector([1.0, 2.0]) * 2, Vector)


@pytest.mark.skipif(not byron.global_symbols.paranoia_mode, reason="L11 occurs only in paranoia mode")
@known_bug('L11', raises=TypeError)
def test_l11_choice_parameter_from_set() -> None:
    parameter = byron.f.choice_parameter({'a', 'b'})()
    parameter.mutate()
    assert parameter.value in {'a', 'b'}
