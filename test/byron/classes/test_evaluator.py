# This file is part of Byron v0.8 <https://pypi.org/project/byron/>
# Copyright (c) 2023-26 Giovanni Squillero and Alberto Tonda
# SPDX-License-Identifier: Apache-2.0

# v1.1 / December 2026 / Claude Code (CC)

import io
import re
import shutil
from collections.abc import Iterator
from pathlib import Path

import pytest
from rich.console import Console

import byron
from byron.classes.evaluator import EvaluatorABC, _format_seconds
from byron.classes.population import Population
from byron.operators.initializers import random_individual


# Mock classes for testing purposes
class MockIndividual:
    def __init__(self, fitness: float | None = None) -> None:
        self.fitness = fitness


class MockPopulation:
    def __init__(self, individuals: list[MockIndividual]) -> None:
        self.individuals = individuals

    def __iter__(self) -> Iterator[MockIndividual]:
        return iter(self.individuals)


class MockEvaluator(EvaluatorABC):
    def __str__(self) -> str:
        return 'MockEvaluator'  # not the default, which holds an address

    def evaluate_population(self, population: Population) -> None:
        for individual in population:
            if individual.fitness is None:
                individual.fitness = 1  # a dummy fitness value
        self._fitness_calls += len(population.individuals)


# Tests for EvaluatorABC


def make_population(extra_parameters: dict | None = None) -> Population:
    """Returns a population with one individual, dumped as `000⏎⏎  XX ⏎`."""
    top_frame = byron.g.sequence([byron.g.macro('000'), byron.g.macro(''), byron.g.macro('  XX ')])
    population = Population(top_frame, extra_parameters)
    population += random_individual(top_frame=top_frame)
    return population


def evaluated_text(population: Population, strip_phenotypes: bool) -> str:
    """Returns the text a PythonEvaluator passes to the fitness function."""
    seen = list()

    @byron.fitness_function
    def fitness(text: str) -> float:
        seen.append(text)
        return 0.0

    byron.evaluator.PythonEvaluator(fitness, strip_phenotypes=strip_phenotypes)(population)
    return seen[0]


def test_evaluator_with_strip_phenotypes_true() -> None:
    assert evaluated_text(make_population(), True) == '000\nXX'


def test_evaluator_with_strip_phenotypes_false() -> None:
    population = make_population()
    assert evaluated_text(population, False) == population.dump_individual(0)


def test_evaluator_with_strip_phenotypes_without_header() -> None:
    """Without the header, stripping keeps the first line of the program."""
    population = make_population({'$dump_header': False})
    assert population.dump_individual(0).startswith('000\n')
    assert evaluated_text(population, True) == '000\nXX'


def test_call_method() -> None:  # check the __call__
    evaluator = MockEvaluator()
    mock_population = MockPopulation([MockIndividual(fitness=None) for _ in range(5)])
    evaluator(mock_population)
    assert all(individual.fitness is not None for individual in mock_population)


def test_fitness_calls_increment() -> None:  # check fitness calls
    evaluator = MockEvaluator()
    mock_population = MockPopulation([MockIndividual(fitness=None) for _ in range(5)])
    initial_calls = evaluator.fitness_calls
    evaluator(mock_population)
    assert evaluator.fitness_calls == initial_calls + len(mock_population.individuals)


def test_strip_phenotypes() -> None:
    raw_dump = "; Automagically written by Byron v0.8 on 16-Dec-2026 at 18:00:00\n000\n\nXX\n111\n"
    expected_result = "000\nXX\n111"
    assert MockEvaluator.strip_phenotypes(raw_dump) == expected_result
    # without the header, the first line is part of the program
    assert MockEvaluator.strip_phenotypes("; Header\n000\n") == "; Header\n000"


def test_strip_phenotypes_with_stripped_population() -> None:
    """Without the header, strip_phenotypes keeps the first line."""
    assert make_population({'$stripped': True}).dump_individual(0) == '000  XX '
    assert evaluated_text(make_population({'$stripped': True}), True) == '000  XX'
    assert evaluated_text(make_population({'$stripped': True}), False) == '000  XX '


def test_tokenize() -> None:
    """The header goes, the tokens are joined by single spaces."""
    population = make_population()
    assert population.dump_individual(0).startswith('; Automagically written by Byron v')
    assert EvaluatorABC.tokenize(population.dump_individual(0)) == '000 XX'
    assert EvaluatorABC.tokenize('(  1\n\t+\n\nx )\n') == '( 1 + x )'


def test_tokenize_keeps_a_first_line_that_is_not_the_header() -> None:
    population = make_population({'$dump_header': False, '_comment': '//'})
    assert EvaluatorABC.tokenize(population.dump_individual(0)) == '000 XX'
    assert EvaluatorABC.tokenize('; a comment\n1 + x') == '; a comment 1 + x'


@pytest.mark.parametrize('comment', [';', '//', '#'])
def test_tokenize_removes_any_header(comment: str) -> None:
    population = make_population({'_comment': comment})
    assert population.dump_individual(0).startswith(f'{comment} Automagically')
    assert EvaluatorABC.tokenize(population.dump_individual(0)) == '000 XX'


def test_not_implemented_evaluate_population() -> None:
    with pytest.raises(TypeError):
        _evaluator = EvaluatorABC()


@pytest.fixture
def mock_population() -> MockPopulation:
    return MockPopulation([MockIndividual(fitness=None) for _ in range(5)])


# Use the fixture in tests
def test_call_method_with_fixture(mock_population: MockPopulation) -> None:
    evaluator = MockEvaluator()
    evaluator(mock_population)
    assert all(individual.fitness is not None for individual in mock_population)


def test_fitness_calls_increment_with_fixture(mock_population: MockPopulation) -> None:
    evaluator = MockEvaluator()
    initial_calls = evaluator.fitness_calls
    evaluator(mock_population)
    assert evaluator.fitness_calls == initial_calls + len(mock_population.individuals)


# todo ask about the fitness implementation
# # Second part:) Mock fitness function not doing well
# def mock_fitness_function(phenotype: str) -> FitnessABC:
#     # Assuming a simple fitness measure: the length of the phenotype
#     fitness_value = len(phenotype)
#     return Scalar(fitness_value)


# class MockIndividual:
#     def __init__(self, phenotype, fitness=None):
#         self.phenotype = phenotype
#         self.fitness = fitness


# class MockPopulation:
#     def __init__(self, individuals):
#         self.individuals = individuals

#     def not_finalized_individuals(self):
#         return [
#             (idx, ind)
#             for idx, ind in enumerate(self.individuals)
#             if ind.fitness is None
#         ]

#     def dump_individual(self, idx):
#         return self.individuals[idx].phenotype
#     def __iter__(self):
#         return iter(self.individuals)

# def test_python_evaluator_initialization():
#     evaluator = PythonEvaluator(
#         mock_fitness_function, backend='thread_pool', strip_phenotypes=True
#     )
#     assert evaluator._fitness_function == mock_fitness_function
#     assert evaluator._backend == 'thread_pool'

# def test_sequential_evaluation():
#     population = MockPopulation(
#         [MockIndividual("abc"), MockIndividual("abcd")]
#     )
#     evaluator = PythonEvaluator(mock_fitness_function, backend=None)
#     evaluator(population)
#     assert all(
#         individual.fitness == len(individual.phenotype)
#         for individual in population.individuals
#     )

# def test_thread_pool_evaluation():
#     population = MockPopulation(
#         [MockIndividual("abc"), MockIndividual("abcd")]
#     )
#     evaluator = PythonEvaluator(
#         mock_fitness_function, backend='thread_pool', max_workers=2
#     )
#     evaluator(population)
#     assert all(
#         individual.fitness == len(individual.phenotype)
#         for individual in population.individuals
#     )

# def test_joblib_evaluation():
#     population = MockPopulation(
#         [MockIndividual("abc"), MockIndividual("abcd")]
#     )
#     evaluator = PythonEvaluator(
#         mock_fitness_function, backend='joblib', max_workers=2
#     )
#     evaluator(population)
#     assert all(
#         individual.fitness == len(individual.phenotype)
#         for individual in population.individuals
#     )

# def test_fitness_calls_increment():
#     population = MockPopulation(
#         [MockIndividual("abc"), MockIndividual("abcd")]
#     )
#     evaluator = PythonEvaluator(mock_fitness_function, backend=None)
#     initial_calls = evaluator.fitness_calls
#     evaluator(population)
#     assert evaluator.fitness_calls == initial_calls + len(
#         population.not_finalized_individuals()
#     )

# def test_invalid_backend():
#     with pytest.raises(NotImplementedError):
#         PythonEvaluator(mock_fitness_function, backend='invalid_backend')


if __name__ == "__main__":
    pytest.main()


@pytest.mark.skipif(shutil.which('make') is None, reason="needs make")
@pytest.mark.parametrize(
    ('output', 'expected'),
    [('3', 3.0), ('3.0', 3.0), ('3 4', (3.0, 4.0)), ('3.0 4', (3.0, 4.0))],
)
def test_makefile_evaluator_parses_floats(
    output: str, expected: float | tuple[float, float], tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """Every token is a float, however the program prints it (M16)."""
    monkeypatch.chdir(tmp_path)
    (tmp_path / 'Makefile').write_text(f'all:\n\t@echo {output}\n', encoding='utf-8')
    population = make_population()
    byron.evaluator.MakefileEvaluator('phenotype.txt')(population)
    fitness = population.individuals[0].fitness
    if isinstance(expected, tuple):
        assert isinstance(fitness, byron.fitness.Lexicographic)
        assert tuple(float(v) for v in fitness) == expected
        assert all(isinstance(v, byron.fitness.Scalar) for v in fitness)
    else:
        assert isinstance(fitness, byron.fitness.Scalar)
        assert float(fitness) == expected


# Statistics of the evaluators (EvaluatorABC.stats), fed by
# ParallelScriptEvaluator

needs_sh = pytest.mark.skipif(shutil.which('sh') is None, reason="needs sh")


def make_varied_population(size: int) -> Population:
    """Returns a population of `size` individuals, each a random integer."""
    top_frame = byron.g.sequence([byron.g.macro('{v}', v=byron.g.integer_parameter(0, 1_000_000))])
    population = Population(top_frame)
    for _ in range(size):
        population += random_individual(top_frame=top_frame)
    return population


def make_script(directory: Path, body: str) -> str:
    """Writes an executable sh script and returns its path."""
    script = directory / 'fitness.sh'
    script.write_text(f'#!/bin/sh\n{body}\n', encoding='utf-8')
    script.chmod(0o755)
    return str(script)


def stats_evaluator(times: list[float], failures: int = 0) -> MockEvaluator:
    """Returns an evaluator with the given times and failures recorded."""
    evaluator = MockEvaluator()
    for k, t in enumerate(times):
        evaluator._record_evaluation(t, k < failures)
    return evaluator


@needs_sh
def test_parallel_script_evaluator_records_evaluations(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.chdir(tmp_path)
    evaluator = byron.evaluator.ParallelScriptEvaluator(make_script(tmp_path, 'echo 1'), 'phenotype.txt')
    evaluator(make_varied_population(5))
    assert evaluator.fitness_calls == 5
    assert len(evaluator._eval_times) == 5
    assert all(t > 0 for t in evaluator._eval_times)
    assert evaluator._eval_failures == 0


@needs_sh
def test_parallel_script_evaluator_counts_failures(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.chdir(tmp_path)
    # the individuals whose number is odd fail
    script = make_script(tmp_path, 'case $(tail -n 1 "$1") in *[13579]) exit 1;; esac\necho 1')
    population = make_varied_population(8)
    expected = sum(int(population.dump_individual(i).split()[-1]) % 2 for i in range(len(population)))
    evaluator = byron.evaluator.ParallelScriptEvaluator(script, 'phenotype.txt', default_result='-1')
    evaluator(population)
    assert len(evaluator._eval_times) == 8
    assert evaluator._eval_failures == expected


@needs_sh
def test_parallel_script_evaluator_counts_a_fatal_failure(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    """Without a default result, the failure that raises is counted too."""
    monkeypatch.chdir(tmp_path)
    evaluator = byron.evaluator.ParallelScriptEvaluator(make_script(tmp_path, 'exit 1'), 'phenotype.txt')
    with pytest.raises(ValueError, match=f'^{re.escape(str(evaluator))} failed to evaluate'):
        evaluator(make_varied_population(3))
    assert len(evaluator._eval_times) == 1
    assert evaluator._eval_failures == 1


def test_time_interval_needs_two_evaluations() -> None:
    assert stats_evaluator([])._time_interval() is None
    assert stats_evaluator([0.5])._time_interval() is None


def test_time_interval_of_equal_times() -> None:
    pytest.importorskip('scipy')
    assert stats_evaluator([0.5, 0.5, 0.5])._time_interval() == (0.5, 0.5, 0.5)


def test_time_interval_brackets_the_mean() -> None:
    pytest.importorskip('scipy')
    mean, low, high = stats_evaluator([0.1, 0.4, 0.2, 0.9, 0.3, 0.5])._time_interval()
    assert mean == pytest.approx(0.4)
    assert low <= mean <= high
    assert low < high


def test_time_interval_is_reproducible_and_resampled() -> None:
    """The same calls give the same intervals; a second call resamples."""
    pytest.importorskip('scipy')
    times = [0.1, 0.4, 0.2, 0.9, 0.3, 0.5, 0.25, 0.7]
    first, second = stats_evaluator(times), stats_evaluator(times)
    assert first._time_interval() == second._time_interval()
    assert first._time_interval() == second._time_interval()
    again = stats_evaluator(times)
    assert again._time_interval() != again._time_interval()


def test_stats_does_not_touch_randy() -> None:
    state = byron.rrandom.state
    evaluator = stats_evaluator([0.1, 0.4, 0.2, 0.9])
    evaluator.fitness_stats(Console(file=io.StringIO()))
    evaluator.time_stats(Console(file=io.StringIO()))
    assert byron.rrandom.state == state


def test_stats_tables() -> None:
    console = Console(file=io.StringIO())
    evaluator = stats_evaluator([0.1, 0.4, 0.2, 0.9], failures=1)
    evaluator._eval_fitness = [10.0, 20.0, 30.0]
    evaluator.fitness_stats(console)
    evaluator.time_stats(console)
    text = console.file.getvalue()
    assert ': Fitness' in text
    assert ': Time' in text
    assert all(h in text for h in ('Total', 'Failed', 'Min', 'Max', 'Mean', 'Median', '95% CI'))
    assert '20.00' in text  # the mean fitness
    assert '400.00 ms' in text  # the mean time
    assert '300.00 ms' in text  # the median time
    assert '1.60 s' in text  # the total time


def test_fitness_stats_and_time_stats_print_one_table_each() -> None:
    evaluator = stats_evaluator([0.1, 0.4], failures=1)
    fitness, time_ = (Console(file=io.StringIO()) for _ in range(2))
    assert evaluator.fitness_stats(fitness) is None
    assert evaluator.time_stats(time_) is None
    assert ': Fitness' in fitness.file.getvalue()
    assert ': Time' not in fitness.file.getvalue()
    assert ': Time' in time_.file.getvalue()
    assert ': Fitness' not in time_.file.getvalue()


def test_stats_table_without_evaluations() -> None:
    console = Console(file=io.StringIO())
    MockEvaluator().fitness_stats(console)
    MockEvaluator().time_stats(console)
    assert '–' in console.file.getvalue()


@pytest.mark.parametrize(
    ('seconds', 'expected'),
    [
        (7200, '2.00 h'),
        (90, '1.50 min'),
        (1.25, '1.25 s'),
        (0.0135, '13.50 ms'),
        (2.41e-6, '2.41 µs'),
        (3e-8, '30.00 ns'),
        (0, '0.00 ns'),
    ],
)
def test_format_seconds(seconds: float, expected: str) -> None:
    assert _format_seconds(seconds) == expected


def test_fitness_values_are_recorded_but_failures() -> None:
    evaluator = MockEvaluator()
    evaluator._record_evaluation(0.1, False, byron.fitness.make_fitness(5))
    evaluator._record_evaluation(0.1, False, byron.fitness.make_fitness([7, 1]))  # first component
    evaluator._record_evaluation(0.1, True, byron.fitness.make_fitness(-1))  # a default, not a result
    evaluator._record_evaluation(0.1, False)  # no fitness
    assert evaluator._eval_fitness == [5.0, 7.0]
    assert evaluator._eval_failures == 1
    assert len(evaluator._eval_times) == 4


def test_fitness_table_values() -> None:
    console = Console(file=io.StringIO())
    evaluator = MockEvaluator()
    for v in (3, 5, 10):
        evaluator._record_evaluation(0.1, False, byron.fitness.make_fitness(v))
    evaluator._record_evaluation(0.1, False, byron.fitness.make_fitness(4))
    evaluator.fitness_stats(console)
    text = console.file.getvalue()
    # min, max, mean, median of 3, 4, 5, 10
    assert re.search(r'│\s+3 │\s+10 │\s+5\.50 │\s+4\.5 │', text)


def test_stats_are_per_instance() -> None:
    stats_evaluator([0.1, 0.2], failures=1)
    assert MockEvaluator()._eval_times == []
    assert MockEvaluator()._eval_failures == 0
    assert MockEvaluator()._eval_fitness == []


@byron.fitness_function
def onemax_fitness(text: str) -> float:
    """A trivial fitness function, module-level so that it can be pickled."""
    return float(len(text))


@pytest.mark.parametrize('backend', [None, 'thread_pool', 'joblib'])
def test_python_evaluator_records_evaluations(backend: str | None) -> None:
    pytest.importorskip('joblib')
    evaluator = byron.evaluator.PythonEvaluator(onemax_fitness, backend=backend, max_workers=2)
    evaluator(make_varied_population(5))
    assert evaluator.fitness_calls == 5
    assert len(evaluator._eval_times) == 5
    assert all(t >= 0 for t in evaluator._eval_times)
    assert evaluator._eval_failures == 0
    assert len(evaluator._eval_fitness) == 5
