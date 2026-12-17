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

"""Smoke tests for `simple_ea`.

The run without `max_fitness` and the reproducibility of consecutive runs
are covered by `test/known_bugs/test_known_bugs.py`.
"""

import pytest
from conftest import reset_operator_statistics

import byron
from byron.classes.population import Population

GENOME_LENGTH = 16
MU = 5


@byron.fitness_function
def onemax(genotype: str) -> float:
    """Counts the ones in the genotype."""
    return float(sum(b == '1' for b in genotype))


@pytest.fixture(scope='module')
def top_frame() -> type:
    """A single macro holding a binary string."""
    return byron.f.sequence([byron.f.macro('{v}', v=byron.f.array_parameter('01', GENOME_LENGTH))])


@pytest.fixture(scope='module')
def evaluator() -> byron.evaluator.PythonEvaluator:
    return byron.evaluator.PythonEvaluator(onemax, strip_phenotypes=True)


def run(top_frame: type, evaluator: byron.evaluator.PythonEvaluator, **kwargs) -> Population:
    """Runs a short `simple_ea` with a fixed seed and fresh operator
    statistics (the statistics leak from one run to the next, see M12)."""
    reset_operator_statistics()
    byron.rrandom.seed(42)
    kwargs = {'mu': MU, 'lambda_': 10, 'max_generation': 5, 'max_fitness': float(GENOME_LENGTH)} | kwargs
    return byron.ea.simple_ea(top_frame, evaluator, **kwargs)


def test_simple_ea_run(top_frame: type, evaluator: byron.evaluator.PythonEvaluator) -> None:
    population = run(top_frame, evaluator)
    assert isinstance(population, Population)
    assert len(population.individuals) == MU
    assert 0 < population.generation <= 5
    assert all(i.finalized and i.valid for i in population.individuals)
    assert all(i.run_paranoia_checks() for i in population.individuals)


def test_simple_ea_improves(top_frame: type, evaluator: byron.evaluator.PythonEvaluator) -> None:
    # Same seed, hence same initial population: the best can only improve
    initial = run(top_frame, evaluator, max_generation=1)
    final = run(top_frame, evaluator, max_generation=10)
    assert max(i.fitness for i in final.individuals) >= max(i.fitness for i in initial.individuals)


def test_simple_ea_stops_at_target(top_frame: type, evaluator: byron.evaluator.PythonEvaluator) -> None:
    # A target already met by the initial population stops the run at once
    population = run(top_frame, evaluator, max_generation=50, max_fitness=1.0)
    assert population.generation == 0


def test_simple_ea_progress_bar(
    top_frame: type, evaluator: byron.evaluator.PythonEvaluator, monkeypatch: pytest.MonkeyPatch
) -> None:
    """An INFO bar of the generations, removed at the end of the run."""
    from byron import logging as byron_logging

    calls = list()
    start_progress = byron_logging.start_progress

    def spy(*args, **kwargs):
        calls.append((args, kwargs))
        return start_progress(*args, **kwargs)

    monkeypatch.setattr(byron_logging, 'start_progress', spy)
    level = byron_logging.get_level()
    byron_logging.set_level(byron_logging.INFO)
    try:
        run(top_frame, evaluator, max_generation=3)
    finally:
        byron_logging.set_level(level)
    assert calls == [(("SimpleEA: Generations",), {'total': 3, 'completed': 0})]
    assert not byron_logging._bars and byron_logging._progress is None


def test_simple_ea_is_reproducible(top_frame: type, evaluator: byron.evaluator.PythonEvaluator) -> None:
    reference = run(top_frame, evaluator)
    other = run(top_frame, evaluator)
    assert [i.dump({'$dump_header': False}) for i in reference.individuals] == [
        i.dump({'$dump_header': False}) for i in other.individuals
    ]
    assert [i.fitness for i in reference.individuals] == [i.fitness for i in other.individuals]
