# This file is part of Byron v0.8 <https://pypi.org/project/byron/>
# Copyright (c) 2023-26 Giovanni Squillero and Alberto Tonda
# SPDX-License-Identifier: Apache-2.0

"""Tests for the individuals that cause problems (`ProblemLog`)."""

import json
import math
import os
import shutil
import time
from pathlib import Path
from typing import Any

import pytest

import byron
from byron.classes.evaluator import EvaluatorABC
from byron.classes.jsonable import Jsonable
from byron.classes.population import Population
from byron.classes.problems import ProblemLog, _outlier_threshold
from byron.fitness import Scalar, reverse_fitness
from byron.operators.initializers import random_individual

BACKENDS = [None, 'thread_pool', 'joblib']
ReversedScalar = reverse_fitness(Scalar)

needs_sh = pytest.mark.skipif(shutil.which('sh') is None, reason="needs sh")
needs_make = pytest.mark.skipif(shutil.which('make') is None, reason="needs make")


class TwoArgumentsError(Exception):
    """An exception that can be pickled, but not unpickled."""

    def __init__(self, a: int, b: int) -> None:
        super().__init__(f"{a} and {b}")


@pytest.fixture(autouse=True)
def in_tmp_path(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    """Runs every test in a temporary directory."""
    monkeypatch.chdir(tmp_path)


def make_population(size: int = 4) -> Population:
    """A population of numbers: 0, 1, 2... in this order."""
    top_frame = byron.g.sequence([byron.g.macro('{v}', v=byron.g.integer_parameter(0, size))])
    population = Population(top_frame)
    found: dict[int, Any] = dict()
    while len(found) < size:
        individual = random_individual(top_frame=top_frame)[0]
        found.setdefault(int(individual.phenotype.split()[-1]), individual)
    for number in sorted(found):
        population += [found[number]]
    return population


def number(phenotype: str) -> int:
    """The number that is the program."""
    return int(phenotype.split()[-1])


@byron.fitness_function
def odd_fails(phenotype: str) -> float:
    """Raises an exception for the odd numbers."""
    if number(phenotype) % 2:
        raise KeyError(f"odd {number(phenotype)}")
    return float(number(phenotype))


@byron.fitness_function
def unpicklable(phenotype: str) -> float:
    raise TwoArgumentsError(1, 2)


@byron.fitness_function(type_=ReversedScalar)
def reversed_fails(phenotype: str) -> float:
    raise ValueError("always")


@byron.fitness_function
def not_a_number(phenotype: str) -> Any:
    return [1.0, math.nan] if number(phenotype) == 1 else [1.0, 2.0]


@byron.fitness_function
def not_a_fitness(phenotype: str) -> Any:
    return "a string"


@byron.fitness_function
def dies(phenotype: str) -> float:
    if number(phenotype) == 2:
        time.sleep(0.5)
        os._exit(1)
    return 1.0


@byron.fitness_function
def plain(phenotype: str) -> float:
    return float(number(phenotype))


def kinds(log: ProblemLog) -> list[str]:
    return [e['kind'] for e in log.entries]


def script(body: str) -> str:
    """Writes an executable sh script and returns its path."""
    path = Path('fitness.sh').absolute()
    path.write_text(f'#!/bin/sh\n{body}\n', encoding='utf-8')
    path.chmod(0o755)
    return str(path)


# PythonEvaluator


@pytest.mark.parametrize('backend', BACKENDS)
def test_python_exception_stops_the_run_but_is_saved(backend: str | None) -> None:
    log = ProblemLog()
    evaluator = byron.evaluator.PythonEvaluator(odd_fails, backend=backend, max_workers=2, problems=log)
    population = make_population()
    with pytest.raises(KeyError, match='odd 1'):
        evaluator(population)
    assert population[0].has_fitness and not population[1].has_fitness
    assert evaluator.fitness_calls == 2
    data = Jsonable.load_status('problems.json.gz')
    (entry,) = data['problems']
    assert entry['kind'] == 'exception' and 'odd_fails' in entry['traceback']
    (individual,) = entry['individuals']
    assert individual['id'] == population[1].id and individual['nodes']
    assert individual['phenotype'] == population[1].phenotype


@pytest.mark.parametrize('backend', BACKENDS)
def test_python_default_result(backend: str | None) -> None:
    """0 is a valid default result."""
    log = ProblemLog()
    evaluator = byron.evaluator.PythonEvaluator(
        odd_fails, backend=backend, max_workers=2, default_result=0, problems=log
    )
    population = make_population()
    evaluator(population)
    assert [float(i.fitness) for i in population.individuals] == [0, 0, 2, 0]
    assert evaluator._eval_failures == 2 and len(evaluator._eval_times) == 4
    assert kinds(log) == ['exception', 'exception']


def test_python_default_result_is_like_the_other_ones() -> None:
    population = make_population(2)
    byron.evaluator.PythonEvaluator(reversed_fails, default_result=5)(population)
    assert all(type(i.fitness) is ReversedScalar for i in population.individuals)
    # an int among floats, even if the first evaluation fails
    source = make_population(3)
    population = Population(source.top_frame)
    population += [source[1], source[0], source[2]]
    byron.evaluator.PythonEvaluator(odd_fails, default_result=0)(population)
    assert {type(i.fitness) for i in population.individuals} == {Scalar}


def test_joblib_exception_that_cannot_be_pickled() -> None:
    evaluator = byron.evaluator.PythonEvaluator(unpicklable, backend='joblib', max_workers=2)
    with pytest.raises(RuntimeError, match='TwoArgumentsError: 1 and 2') as info:
        evaluator(make_population(2))
    assert any('unpicklable' in note for note in info.value.__notes__)


def test_joblib_worker_crash() -> None:
    log = ProblemLog()
    evaluator = byron.evaluator.PythonEvaluator(dies, backend='joblib', max_workers=2, default_result=0, problems=log)
    population = make_population()
    with pytest.raises(RuntimeError):
        evaluator(population)
    assert kinds(log) == ['worker-crash']
    saved = {i['id'] for i in log.entries[0]['individuals']}
    assert saved == {i.id for i in population.individuals if not i.has_fitness}
    assert population[2].id in saved


def test_nan_and_not_a_fitness() -> None:
    log = ProblemLog()
    population = make_population()
    byron.evaluator.PythonEvaluator(not_a_number, problems=log)(population)
    assert kinds(log) == ['nan'] and population[1].has_fitness
    with pytest.raises(TypeError):
        byron.evaluator.PythonEvaluator(not_a_fitness, problems=log)(make_population())
    assert kinds(log) == ['nan', 'exception']


def test_user_check() -> None:
    seen = list()

    def check(phenotype: str, fitness: Any, result: Any) -> str | None:
        seen.append(result)
        return 'two' if float(fitness) == 2 else None

    log = ProblemLog(check=check)
    byron.evaluator.PythonEvaluator(plain, problems=log)(make_population())
    assert kinds(log) == ['two'] and seen == [None] * 4


# External evaluators


@needs_sh
@pytest.mark.parametrize(
    ('body', 'kind'),
    [
        ('kill -SEGV $$', 'crash'),
        ('exit 139', 'crash'),
        ('exit 3', 'exit-status'),
        ('sleep 5', 'timeout'),
        ('true', 'no-output'),
        ('echo hello', 'bad-output'),
    ],
)
def test_script_failures(body: str, kind: str) -> None:
    """The same kinds for one individual and for a batch, tolerated with a
    default result only."""
    for evaluator_class, args, size in (
        (byron.evaluator.ParallelScriptEvaluator, ('phenotype.txt',), 1),
        (byron.evaluator.PopulationScriptEvaluator, (), 2),
    ):
        log = ProblemLog()
        population = make_population(2)
        evaluator_class(script(body), *args, timeout=1, default_result='-1', problems=log)(population)
        assert all(float(i.fitness) == -1 for i in population.individuals)
        assert set(kinds(log)) == {kind}
        assert all(len(e['individuals']) == size for e in log.entries)
        with pytest.raises(ValueError, match='default_result'):
            evaluator_class(script(body), *args, timeout=1, problems=True)(make_population(2))


@needs_make
@pytest.mark.parametrize(
    ('recipe', 'kind'), [('exit 1', 'exit-status'), ('true', 'no-output'), ('echo hello', 'bad-output')]
)
def test_makefile_failures(recipe: str, kind: str) -> None:
    Path('Makefile').write_text(f'all:\n\t@{recipe}\n', encoding='utf-8')
    log = ProblemLog()
    population = make_population(2)
    byron.evaluator.MakefileEvaluator('p.txt', default_result='-1', problems=log)(population)
    assert kinds(log) == [kind, kind]
    assert all(float(i.fitness) == -1 for i in population.individuals)
    assert log.entries[0]['individuals'][0]['file'] == 'p.txt'


@needs_make
def test_makefile_cleaner_that_raises() -> None:
    Path('Makefile').write_text('all:\n\t@echo one two\n', encoding='utf-8')
    evaluator = byron.evaluator.MakefileEvaluator('p.txt', stdout_cleaner=lambda s: float(s.split()[5]))
    with pytest.raises(ValueError, match='unreadable output') as info:
        evaluator(make_population(1))
    assert isinstance(info.value.__cause__, IndexError)


@needs_sh
def test_batch_with_one_unreadable_line_and_one_nan() -> None:
    log = ProblemLog()
    population = make_population(3)
    evaluator = byron.evaluator.PopulationScriptEvaluator(
        script('echo 1; echo hello; echo nan'), default_result='-1', problems=log
    )
    evaluator(population)
    assert kinds(log) == ['bad-output', 'nan']
    assert [e['individuals'][0]['id'] for e in log.entries] == [population[1].id, population[2].id]
    assert [float(i.fitness) for i in population.individuals[:2]] == [1, -1]


@needs_sh
def test_batch_with_the_wrong_number_of_lines() -> None:
    log = ProblemLog()
    evaluator = byron.evaluator.PopulationScriptEvaluator(script('echo 1'), default_result='-1', problems=log)
    evaluator(make_population(3))
    assert kinds(log) == ['bad-output'] and len(log.entries[0]['individuals']) == 3


@needs_sh
@pytest.mark.parametrize('stderr', [False, True])
def test_standard_error(stderr: bool) -> None:
    body = 'echo warning >&2; for f in "$@"; do echo 1; done'
    for evaluator_class, args, count in (
        (byron.evaluator.ParallelScriptEvaluator, ('phenotype.txt',), 2),
        (byron.evaluator.PopulationScriptEvaluator, (), 1),
    ):
        log = ProblemLog(stderr=stderr)
        population = make_population(2)
        evaluator_class(script(body), *args, problems=log)(population)
        assert all(float(i.fitness) == 1 for i in population.individuals)
        assert kinds(log) == ['stderr'] * (count if stderr else 0)


def test_missing_script_is_not_a_problem() -> None:
    log = ProblemLog()
    with pytest.raises(FileNotFoundError):
        byron.evaluator.ParallelScriptEvaluator('./missing.sh', 'p.txt', problems=log)(make_population(1))
    assert not log.entries and not log.path.exists()


@needs_sh
def test_population_script_has_no_slowest() -> None:
    with pytest.warns(UserWarning, match='slowest'):
        byron.evaluator.PopulationScriptEvaluator(script('echo 1'), problems=ProblemLog(slowest=1))


# The slowest individuals


def test_slowest_are_the_same_as_keeping_all() -> None:
    log = ProblemLog(slowest=3)
    population = make_population(9)
    times = [0.2, 0.9, 0.1, 0.9, 0.3, 0.5, 0.9, 0.05, 0.9]
    for seconds, individual in zip(times, population.individuals):
        log.record_time(seconds, individual, individual.phenotype, 'p.txt')
    slowest = log.to_json()['slowest']
    expected = sorted(range(9), key=lambda i: (-times[i], i))[:3]
    assert [s['individual']['id'] for s in slowest] == [population[i].id for i in expected]


def test_outlier_threshold() -> None:
    times = [1.0, 1.1, 0.9, 1.2, 0.8] * 20
    threshold = _outlier_threshold([*times, 1000.0, 2000.0])
    assert threshold is not None and 1.2 < threshold < 3
    assert _outlier_threshold([1.0] * 100) is None  # all equal
    assert _outlier_threshold(times[:5]) is None  # too few
    assert _outlier_threshold([0.0, *times]) is not None


@pytest.mark.parametrize('backend', BACKENDS)
def test_slowest_in_a_file(backend: str | None) -> None:
    evaluator = byron.evaluator.PythonEvaluator(plain, backend=backend, max_workers=2, problems=ProblemLog(slowest=2))
    evaluator(make_population(12))
    data = Jsonable.load_status('problems.json.gz')
    assert data['times'] == evaluator._eval_times and data['problems'] == []
    assert [s['seconds'] for s in data['slowest']] == sorted(evaluator._eval_times, reverse=True)[:2]
    assert all(s['individual']['fitness'] for s in data['slowest'])


# The file


def test_nothing_without_the_option(tmp_path: Path) -> None:
    byron.evaluator.PythonEvaluator(odd_fails, default_result=0)(make_population())
    byron.evaluator.PythonEvaluator(plain, problems=True)(make_population())  # no problems
    assert list(tmp_path.iterdir()) == []


def test_plain_json_and_existing_files(tmp_path: Path) -> None:
    for _ in range(3):
        byron.evaluator.PythonEvaluator(odd_fails, default_result=0, problems='out/p.json')(make_population())
    assert sorted(p.name for p in Path('out').iterdir()) == ['p-1.json', 'p-2.json', 'p.json']
    assert json.loads(Path('out/p.json').read_text(encoding='utf-8'))['format'] == 'byron-problems/1'


def test_duplicates_and_limit(caplog: pytest.LogCaptureFixture) -> None:
    log = ProblemLog(max_per_kind=2)
    population = make_population(5)
    for _ in range(2):
        for i in population.individuals:
            log.record('timeout', "slow", [(i, i.phenotype, 'p.txt')])
    assert len(log.entries) == 2 and [e['count'] for e in log.entries] == [2, 2]
    assert log.counts == {'timeout': 10}
    assert sum('only counted' in r.getMessage() for r in caplog.records) == 1


def test_a_file_that_cannot_be_written(tmp_path: Path) -> None:
    (tmp_path / 'file').write_text('', encoding='utf-8')
    population = make_population()
    evaluator = byron.evaluator.PythonEvaluator(odd_fails, default_result=0, problems='file/p.json')
    with pytest.warns(RuntimeWarning, match='Failed to save the problems'):
        evaluator(population)
    assert all(i.has_fitness for i in population.individuals)


def test_a_subclass_without_init_still_works() -> None:
    class Minimal(EvaluatorABC):
        def __init__(self) -> None:
            pass

        def evaluate_population(self, population: Population) -> None:
            pass

    Minimal()(make_population(1))


def test_the_run_is_the_same_with_and_without_a_log() -> None:
    runs = list()
    for problems in (None, ProblemLog(slowest=5)):
        byron.rrandom.seed(42)
        bits = byron.g.macro('{v}', v=byron.g.integer_parameter(0, 1000))
        top_frame = byron.g.sequence([byron.g.bunch([bits], size=(1, 5))])
        evaluator = byron.evaluator.PythonEvaluator(odd_fails, default_result=0, problems=problems)
        parameters = {'mu': 8, 'lambda_': 6, 'max_generation': 6}
        population = byron.ea.simple_ea(top_frame, evaluator, parameters=parameters, checkpoint_file=None)
        runs.append([(i.phenotype.split('\n', 1)[1], float(i.fitness)) for i in population.individuals])
    assert runs[0] == runs[1]


def test_comment_symbol_is_saved() -> None:
    """The comment symbol of the population, for `byron problems`."""
    population = make_population()
    population.update_extra_parameters({'_comment': '//'})
    byron.evaluator.PythonEvaluator(odd_fails, default_result=0, problems=True)(population)
    assert Jsonable.load_status('problems.json.gz')['comment'] == '//'


def test_extension_is_saved() -> None:
    """The extension of the phenotypes, for `byron checkpoint`."""
    for evaluator, extension in (
        (byron.evaluator.PythonEvaluator(plain), ''),
        (byron.evaluator.ParallelScriptEvaluator('./x.sh', 'x.go'), '.go'),
        (byron.evaluator.MakefileEvaluator('x.s'), '.s'),
        (byron.evaluator.PopulationScriptEvaluator('./x.sh', filename_format='ind_{i:x}.c'), '.c'),
    ):
        assert evaluator.extension == evaluator.stats_to_json()['extension'] == extension
