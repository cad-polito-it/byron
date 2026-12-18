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
# v1 / January 2024 / Squillero (GX)
# v1.1 / December 2026 / Claude Code (CC)

import shutil
from pathlib import Path

import pytest

import byron
from byron.classes.evaluator import EvaluatorABC
from byron.classes.population import Population
from byron.operators.initializers import random_individual


# Mock classes for testing purposes
class MockIndividual:
    def __init__(self, fitness=None):
        self.fitness = fitness


class MockPopulation:
    def __init__(self, individuals):
        self.individuals = individuals

    def __iter__(self):
        return iter(self.individuals)


class MockEvaluator(EvaluatorABC):
    def evaluate_population(self, population: MockPopulation) -> None:
        for individual in population:
            if individual.fitness is None:
                individual.fitness = 1  # a dummy fitness value
        self._fitness_calls += len(population.individuals)


# Tests for EvaluatorABC


def make_population(extra_parameters: dict | None = None) -> Population:
    """Returns a population with one individual, dumped as `000⏎⏎  XX ⏎`."""
    top_frame = byron.f.sequence([byron.f.macro('000'), byron.f.macro(''), byron.f.macro('  XX ')])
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


def test_evaluator_with_strip_phenotypes_true():
    assert evaluated_text(make_population(), True) == '000\nXX'


def test_evaluator_with_strip_phenotypes_false():
    population = make_population()
    assert evaluated_text(population, False) == population.dump_individual(0)


def test_evaluator_with_strip_phenotypes_without_header():
    """Without the header, stripping keeps the first line of the program."""
    population = make_population({'$dump_header': False})
    assert population.dump_individual(0).startswith('000\n')
    assert evaluated_text(population, True) == '000\nXX'


def test_call_method():  # check the __call__
    evaluator = MockEvaluator()
    mock_population = MockPopulation([MockIndividual(fitness=None) for _ in range(5)])
    evaluator(mock_population)
    assert all(individual.fitness is not None for individual in mock_population)


def test_fitness_calls_increment():  # check fitness calls
    evaluator = MockEvaluator()
    mock_population = MockPopulation([MockIndividual(fitness=None) for _ in range(5)])
    initial_calls = evaluator.fitness_calls
    evaluator(mock_population)
    assert evaluator.fitness_calls == initial_calls + len(mock_population.individuals)


def test_strip_phenotypes():
    raw_dump = "; Automagically written by Byron v0.8 on 16-Dec-2026 at 18:00:00\n000\n\nXX\n111\n"
    expected_result = "000\nXX\n111"
    assert MockEvaluator.strip_phenotypes(raw_dump) == expected_result
    # without the header, the first line is part of the program
    assert MockEvaluator.strip_phenotypes("; Header\n000\n") == "; Header\n000"


def test_strip_phenotypes_with_stripped_population():
    """Without the header, strip_phenotypes keeps the first line."""
    assert make_population({'$stripped': True}).dump_individual(0) == '000  XX '
    assert evaluated_text(make_population({'$stripped': True}), True) == '000  XX'
    assert evaluated_text(make_population({'$stripped': True}), False) == '000  XX '


def test_tokenize():
    """The header goes, the tokens are joined by single spaces."""
    population = make_population()
    assert population.dump_individual(0).startswith('; Automagically written by Byron v')
    assert EvaluatorABC.tokenize(population.dump_individual(0)) == '000 XX'
    assert EvaluatorABC.tokenize('(  1\n\t+\n\nx )\n') == '( 1 + x )'


def test_tokenize_keeps_a_first_line_that_is_not_the_header():
    population = make_population({'$dump_header': False, '_comment': '//'})
    assert EvaluatorABC.tokenize(population.dump_individual(0)) == '000 XX'
    assert EvaluatorABC.tokenize('; a comment\n1 + x') == '; a comment 1 + x'


@pytest.mark.parametrize('comment', [';', '//', '#'])
def test_tokenize_removes_any_header(comment: str):
    population = make_population({'_comment': comment})
    assert population.dump_individual(0).startswith(f'{comment} Automagically')
    assert EvaluatorABC.tokenize(population.dump_individual(0)) == '000 XX'


def test_not_implemented_evaluate_population():
    with pytest.raises(TypeError):
        evaluator = EvaluatorABC()


@pytest.fixture
def mock_population():
    return MockPopulation([MockIndividual(fitness=None) for _ in range(5)])


# Use the fixture in tests
def test_call_method_with_fixture(mock_population):
    evaluator = MockEvaluator()
    evaluator(mock_population)
    assert all(individual.fitness is not None for individual in mock_population)


def test_fitness_calls_increment_with_fixture(mock_population):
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
    output: str, expected, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """Every token is a float, however the program prints it (M16)."""
    monkeypatch.chdir(tmp_path)
    (tmp_path / 'Makefile').write_text(f'all:\n\t@echo {output}\n')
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
