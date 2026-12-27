# This file is part of Byron v0.8 <https://pypi.org/project/byron/>
# Copyright (c) 2023-26 Giovanni Squillero and Alberto Tonda
# SPDX-License-Identifier: Apache-2.0

"""Smoke tests for `simple_ea`.

The run without `max_fitness` and the reproducibility of consecutive runs
are covered by `test/known_bugs/test_known_bugs.py`.
"""

import json
import logging
import re
from pathlib import Path
from time import perf_counter_ns

import pytest
from conftest import reset_operator_statistics
from rich.console import Console

import byron
from byron import logging as byron_logging
from byron.classes.individual import Individual
from byron.classes.population import Population
from byron.ea.parameter_picker import ParameterPicker
from byron.ea.simple_ea import _run_summary, _RunTotals
from byron.registry import operator_key
from byron.user_messages import ByronError, ByronOperatorFailure

GENOME_LENGTH = 16
MU = 5


@byron.fitness_function
def onemax(phenotype: str) -> float:
    """Counts the ones in the phenotype."""
    return float(sum(b == '1' for b in phenotype))


@pytest.fixture(scope='module')
def top_frame() -> type:
    """A single macro holding a binary string."""
    return byron.g.sequence([byron.g.macro('{v}', v=byron.g.array_parameter('01', GENOME_LENGTH))])


@pytest.fixture(scope='module')
def evaluator() -> byron.evaluator.PythonEvaluator:
    return byron.evaluator.PythonEvaluator(onemax, strip_phenotypes=True)


def run(top_frame: type, evaluator: byron.evaluator.PythonEvaluator, **kwargs: object) -> Population:
    """Runs a short `simple_ea` with a fixed seed and fresh operator
    statistics (the statistics leak from one run to the next, see M12)."""
    reset_operator_statistics()
    byron.rrandom.seed(42)
    # the parameters of the call are merged into the defaults
    kwargs = {'max_fitness': float(GENOME_LENGTH)} | kwargs
    defaults = {'mu': MU, 'lambda_': 10, 'max_generation': 5}
    given = kwargs.get('parameters', {})
    # a default is dropped when the call names it by an alias
    aliased = ParameterPicker.canonical({k: v for k, v in given.items() if k not in ('mu', 'lambda_')})
    kwargs['parameters'] = {k: v for k, v in defaults.items() if k not in aliased} | given
    return byron.ea.simple_ea(top_frame, evaluator, **kwargs)


def test_greek_aliases_of_the_parameters(top_frame: type, evaluator: byron.evaluator.PythonEvaluator) -> None:
    """`μ` and `λ` stand for `mu` and `lambda_`."""
    population = run(top_frame, evaluator, parameters={'μ': 7, 'λ': 5}, max_fitness=None)
    assert len(population.individuals) == 7
    with pytest.raises(TypeError, match='given twice'):
        run(top_frame, evaluator, parameters={'mu': 7, 'μ': 5})


def test_max_generation_in_the_parameters(top_frame: type, evaluator: byron.evaluator.PythonEvaluator) -> None:
    """A constant parameter of the picker."""
    population = run(top_frame, evaluator, parameters={'mu': MU, 'max_generation': 2}, max_fitness=None)
    assert population.generation == 2
    assert population.ea_state['parameter_picker']['max_generation'] == 2


def test_simple_ea_run(top_frame: type, evaluator: byron.evaluator.PythonEvaluator) -> None:
    population = run(top_frame, evaluator)
    assert isinstance(population, Population)
    assert len(population.individuals) == MU
    assert 0 < population.generation <= 5
    assert all(i.finalized and i.has_fitness and i.valid for i in population.individuals)
    assert all(i.run_paranoia_checks() for i in population.individuals)


def test_simple_ea_improves(top_frame: type, evaluator: byron.evaluator.PythonEvaluator) -> None:
    # Same seed, hence same initial population: the best can only improve
    initial = run(top_frame, evaluator, parameters={'max_generation': 1})
    final = run(top_frame, evaluator, parameters={'max_generation': 10})
    assert max(i.fitness for i in final.individuals) >= max(i.fitness for i in initial.individuals)


def test_simple_ea_stops_at_target(top_frame: type, evaluator: byron.evaluator.PythonEvaluator) -> None:
    # A target already met by the initial population stops the run at once
    population = run(top_frame, evaluator, max_fitness=1.0, parameters={'max_generation': 50})
    assert population.generation == 0


def test_simple_ea_progress_bar(
    top_frame: type, evaluator: byron.evaluator.PythonEvaluator, monkeypatch: pytest.MonkeyPatch
) -> None:
    """An INFO bar of the generations, removed at the end of the run."""
    from byron import logging as byron_logging

    calls = list()
    start_progress = byron_logging.start_progress

    def spy(*args: object, **kwargs: object) -> object:
        calls.append((args, kwargs))
        return start_progress(*args, **kwargs)

    monkeypatch.setattr(byron_logging, 'start_progress', spy)
    level = byron_logging.get_level()
    byron_logging.set_level(byron_logging.INFO)
    try:
        run(top_frame, evaluator, parameters={'max_generation': 3})
    finally:
        byron_logging.set_level(level)
    assert calls == [(("SimpleEA: Generations",), {'total': 3, 'completed': 0})]
    assert not byron_logging._bars and byron_logging._progress is None


def test_simple_ea_is_reproducible(top_frame: type, evaluator: byron.evaluator.PythonEvaluator) -> None:
    reference = run(top_frame, evaluator)
    other = run(top_frame, evaluator)
    assert [i.create_phenotype({'$dump_header': False}) for i in reference.individuals] == [
        i.create_phenotype({'$dump_header': False}) for i in other.individuals
    ]
    assert [i.fitness for i in reference.individuals] == [i.fitness for i in other.individuals]


def test_simple_ea_lambda_counts_calls_that_work(top_frame: type, evaluator: byron.evaluator.PythonEvaluator) -> None:
    # The genome is one array parameter: most operators abort, and used to
    # leave empty generations. `lambda_` is the number of calls that work, so
    # the aborted ones are redrawn: every generation has exactly `lambda_`
    from byron.status import get_operators

    generations = 5
    run(top_frame, evaluator, max_fitness=None, parameters={'max_generation': generations})
    worked = sum(op.stats.calls - op.stats.aborts for op in get_operators() if op.num_parents is not None)
    assert worked == 10 * generations


def test_simple_ea_gives_up_without_offspring(
    top_frame: type, evaluator: byron.evaluator.PythonEvaluator, monkeypatch: pytest.MonkeyPatch
) -> None:
    # Redrawing never ends if no operator can create offspring: it stops
    # with the most frequent reason, as for the initializers
    import importlib

    @byron.genetic_operator(num_parents=1)
    def _always_aborts(parent: Individual, strength: float = 1.0) -> list:
        raise ByronOperatorFailure("nothing to change")

    monkeypatch.setattr(importlib.import_module('byron.ea.simple_ea'), 'MAX_ATTEMPTS', 20)
    initializers = [op for op in byron.status.get_operators() if op.num_parents is None]
    with pytest.raises(ByronError, match='nothing to change'):
        run(top_frame, evaluator, operators=[*initializers, _always_aborts])


def test_simple_ea_saves_the_arguments_of_the_operator_picker(
    top_frame: type, evaluator: byron.evaluator.PythonEvaluator
) -> None:
    """They go in the population, as JSON, the fallback by name."""
    fallback = byron.op.parameter_mutation_array
    population = run(top_frame, evaluator, operator_picker_init={'temperature': 0.5, 'fallback_arm': fallback})
    saved = json.loads(json.dumps(population.ea_state['operator_picker_init']))
    assert saved == {'temperature': 0.5, 'fallback_arm': operator_key(fallback)}
    # resuming without them keeps the saved ones; the given ones replace them
    resumed = run(top_frame, evaluator, population=population, parameters={'max_generation': 7})
    assert resumed.ea_state['operator_picker_init'] == population.ea_state['operator_picker_init']
    resumed = run(
        top_frame,
        evaluator,
        population=resumed,
        operator_picker_init={'temperature': 1.0},
        parameters={'max_generation': 9},
    )
    assert resumed.ea_state['operator_picker_init'] == {'temperature': 1.0, 'fallback_arm': operator_key(fallback)}


def test_population_picker_stats(top_frame: type, evaluator: byron.evaluator.PythonEvaluator) -> None:
    """One row per operator of the picker, also after a round trip."""
    population = run(top_frame, evaluator)
    console = Console(record=True)
    assert population.picker_stats(console) is None  # shown once in notebooks
    text = console.export_text()
    assert "Operator Picker" in text and "Probability" in text
    # the operators that cannot be picked are shown only on request
    inactive = Console(record=True)
    population.picker_stats(inactive, inactive=True)
    full = inactive.export_text()
    assert all(op.__name__ in full for op in population.operators)
    assert len(full) > len(text)
    loaded = Population(top_frame)
    loaded.from_json(json.loads(json.dumps(population.to_json())))
    again = Console(record=True)
    loaded.picker_stats(again)
    assert again.export_text() == text


def test_population_picker_stats_without_a_run(top_frame: type, caplog: pytest.LogCaptureFixture) -> None:
    console = Console(record=True)
    Population(top_frame).picker_stats(console)
    assert console.export_text() == ''
    assert any('no state of the operator picker' in r.getMessage() for r in caplog.records)


@pytest.mark.parametrize('limit', [0, 1, 3])
def test_max_generation_counts_generations(
    limit: int, top_frame: type, evaluator: byron.evaluator.PythonEvaluator
) -> None:
    """0 stops after the initialization, 1 after the first generation, ..."""
    population = run(top_frame, evaluator, parameters={'max_generation': limit}, max_fitness=None)
    assert population.generation == limit


def test_no_max_generation_runs_until_the_fitness(top_frame: type, evaluator: byron.evaluator.PythonEvaluator) -> None:
    population = run(top_frame, evaluator, max_fitness=float(GENOME_LENGTH), parameters={'max_generation': None})
    assert float(population.individuals[0].fitness) == GENOME_LENGTH


INDIVIDUAL = r"𝐢\d+ ⚝\d+ ┈ \S+Ƒ ┈ Δ𝐻 [+-]\d+\.\d{4}$"
POPULATION = r"Gen \d+ ┈ 𝐻 \d+\.\d{4} ┈ σ \d+\.\d{3} ┈ 🧬 \d+/\d+ ┈ .*f\(\) [\d,]+ ┈ ⌛ \d+:\d\d:\d\d\.\d\d"
COMPLETED = r"Gen \d+ \(\w+\) ┈ 🧬 \d+/\d+ ┈ 𝐻 \d+\.\d{4}$"


def logged(caplog: pytest.LogCaptureFixture, mark: str) -> list[str]:
    """Returns the messages logged by `simple_ea` that contain `mark`."""
    return [m for m in (r.getMessage() for r in caplog.records) if m.startswith('SimpleEA: ') and mark in m]


def test_simple_ea_log(
    top_frame: type, evaluator: byron.evaluator.PythonEvaluator, caplog: pytest.LogCaptureFixture
) -> None:
    """One format for an individual and one for the population."""
    byron_logging.LOG_LAPSES.clear()  # the previous tests may silence this one
    with caplog.at_level(logging.INFO, logger='byron'):
        population = run(top_frame, evaluator, max_fitness=None, parameters={'max_generation': 2})
    assert re.search(INDIVIDUAL, logged(caplog, '🍀')[0])
    assert re.search(POPULATION + r" \(last \d+\.\d\ds\)$", logged(caplog, 'σ')[0])
    [completed] = logged(caplog, '🍦')
    assert re.search(COMPLETED, completed) and "Gen 2 (max_generation)" in completed
    [evaluations] = logged(caplog, '/call')
    assert re.search(r"SimpleEA: ⌛ 0:00:\d\d\.\d\d ┈ f\(\) [\d,]+ ┈ \S+ \S+/call ┈ [\d,.]+ calls/s", evaluations)
    # the outcomes add up to the calls
    [outcomes] = logged(caplog, 'Genetic operators')
    counts = re.fullmatch(r"SimpleEA: Genetic operators: 👍([\d,]+) 👎([\d,]+) 😐([\d,]+) ❌([\d,]+)", outcomes)
    assert counts is not None
    calls = sum(op.stats.calls for op in byron.status.get_operators() if op.num_parents is not None)
    assert sum(int(c.replace(',', '')) for c in counts.groups()) == calls > 0
    [best] = logged(caplog, '🏆')
    assert re.search(INDIVIDUAL, best) and f"𝐢{population[0].id} " in best

    caplog.clear()
    with caplog.at_level(logging.INFO, logger='byron'):
        run(top_frame, evaluator, population=population, max_fitness=None, parameters={'max_generation': 2})
    assert re.search(INDIVIDUAL, logged(caplog, 'Resumed')[0])
    # no generation is run: the totals are those of the previous run
    assert re.search(COMPLETED, logged(caplog, '🍦')[0])
    assert logged(caplog, 'Genetic operators') == [outcomes]


@pytest.mark.parametrize(
    'reason, kwargs',
    [
        ('stopper', {'stopper': lambda p: p.generation >= 1}),
        ('max_generation', {'max_fitness': None}),
        ('max_fitness', {'max_fitness': 0.0}),
    ],
)
def test_the_log_tells_why_the_run_stopped(
    reason: str,
    kwargs: dict,
    top_frame: type,
    evaluator: byron.evaluator.PythonEvaluator,
    caplog: pytest.LogCaptureFixture,
) -> None:
    with caplog.at_level(logging.INFO, logger='byron'):
        run(top_frame, evaluator, **kwargs)
    assert f" ({reason}) ┈ " in logged(caplog, '🍦')[0]


def test_the_totals_leave_out_the_previous_runs(top_frame: type) -> None:
    """An evaluator used twice does not mix the two runs."""
    evaluator = byron.evaluator.PythonEvaluator(onemax, strip_phenotypes=True)
    first = run(top_frame, evaluator, max_fitness=None).ea_state['run']
    calls = evaluator.fitness_calls
    assert first['fitness_calls'] == first['timed_calls'] == calls
    second = run(top_frame, evaluator, max_fitness=None).ea_state['run']
    assert second['fitness_calls'] == evaluator.fitness_calls - calls > 0


def test_the_totals_go_on_when_resuming(top_frame: type, tmp_path: Path) -> None:
    """The time, the evaluations and the outcomes of all the sessions."""
    path = tmp_path / 'checkpoint.json'
    first = byron.evaluator.PythonEvaluator(onemax, strip_phenotypes=True)
    saved = run(top_frame, first, max_fitness=None, checkpoint_file=path, parameters={'max_generation': 2})
    before = saved.ea_state['run'] | {'elapsed': 1000.0}
    data = json.loads(path.read_text(encoding='utf-8'))
    data['ea_state']['run'] = before
    path.write_text(json.dumps(data), encoding='utf-8')

    second = byron.evaluator.PythonEvaluator(onemax, strip_phenotypes=True)
    after = run(top_frame, second, max_fitness=None, checkpoint_file=path, resume=True).ea_state['run']
    assert 1000 < after['elapsed'] < 1100
    assert after['fitness_calls'] == after['timed_calls'] == second.fitness_calls > before['fitness_calls']
    # three more generations of 10 calls that work
    worked = [t['operator_calls'] - t['aborts'] for t in (before, after)]
    assert worked == [20, 50]
    assert after['machines'] == before['machines'] and len(after['machines']) == 1


@pytest.mark.parametrize('machine', ['same', 'other', None])
def test_a_different_machine_gives_a_warning(
    machine: str | None, top_frame: type, tmp_path: Path, caplog: pytest.LogCaptureFixture
) -> None:
    """None is an older checkpoint, without the totals."""
    path = tmp_path / 'checkpoint.json'
    evaluator = byron.evaluator.PythonEvaluator(onemax, strip_phenotypes=True)
    run(top_frame, evaluator, max_fitness=None, checkpoint_file=path, parameters={'max_generation': 1})
    data = json.loads(path.read_text(encoding='utf-8'))
    if machine is None:
        del data['ea_state']['run'], data['ea_state']['evaluator_stats']['calls']
    elif machine == 'other':
        data['ea_state']['run']['machines'] = ['Abacus, 1 core']
    path.write_text(json.dumps(data), encoding='utf-8')

    # the mark at the end stays when the run is resumed again
    for limit, warnings in ((2, 1), (3, 0)):
        caplog.clear()
        evaluator = byron.evaluator.PythonEvaluator(onemax, strip_phenotypes=True)
        with caplog.at_level(logging.INFO, logger='byron'):
            run(
                top_frame,
                evaluator,
                max_fitness=None,
                checkpoint_file=path,
                resume=True,
                parameters={'max_generation': limit},
            )
        changed = [r for r in caplog.records if 'the machine changed' in r.getMessage()]
        assert [r.levelno for r in changed] == [logging.WARNING] * (warnings if machine == 'other' else 0)
        assert len(logged(caplog, '⚠️ 2 machines')) == (machine == 'other')


@pytest.mark.parametrize(
    'timed, expected',
    [
        ((200, 300.0, 50), "f() 200 (50 failed, 25%) ┈ 1.50 s/call ┈ 2.0 calls/s (3.0× parallel)"),
        ((200, 50.0, 0), "f() 200 ┈ 250.00 ms/call ┈ 2.0 calls/s"),
        # an evaluator that records neither times nor failures
        ((0, 0.0, 0), "f() 200 ┈ 2.0 calls/s"),
    ],
)
def test_summary_of_the_evaluations(
    timed: tuple[int, float, int], expected: str, top_frame: type, evaluator: byron.evaluator.PythonEvaluator
) -> None:
    population = run(top_frame, evaluator, max_fitness=None, parameters={'max_generation': 0})
    calls, seconds, failed = timed
    saved = {
        'elapsed': 100.0,
        'fitness_calls': 200,
        'timed_calls': calls,
        'timed_seconds': seconds,
        'failed_calls': failed,
    }
    totals = _RunTotals(evaluator, population.operators, perf_counter_ns(), saved)
    # whole seconds after the first minute
    assert _run_summary(population, totals, 'stopper')[1] == f"⌛ 0:01:40 ┈ {expected}"
