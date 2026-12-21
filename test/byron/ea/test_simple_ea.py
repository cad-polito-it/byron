# This file is part of Byron v0.8 <https://pypi.org/project/byron/>
# Copyright (c) 2023-26 Giovanni Squillero and Alberto Tonda
# SPDX-License-Identifier: Apache-2.0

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
    kwargs = {
        'parameter_picker_init': {'mu': MU, 'lambda_': 10},
        'max_generation': 5,
        'max_fitness': float(GENOME_LENGTH),
    } | kwargs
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
