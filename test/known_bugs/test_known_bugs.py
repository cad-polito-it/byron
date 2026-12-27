# This file is part of Byron v0.8 <https://pypi.org/project/byron/>
# Copyright (c) 2023-26 Giovanni Squillero and Alberto Tonda
# SPDX-License-Identifier: Apache-2.0

"""Regression tests for the defects catalogued in `extras/known-bugs.md`.

Each test checks the correct behavior and is marked as a strict expected
failure that names the bug ID. When a bug is fixed, its test passes, pytest
reports it as XPASS(strict) and fails the run: remove the marker together
with the entry in `extras/known-bugs.md`.
"""

import importlib
import json
import re
import shutil
import sys
import warnings
from collections import defaultdict
from collections.abc import Collection
from datetime import datetime
from pathlib import Path

import networkx as nx
import numpy as np
import pytest
from conftest import reset_operator_statistics

import byron
from byron.classes import readymade_macros
from byron.classes._individual_as import patch_pos
from byron.classes.frame import MacroBunch
from byron.classes.ids import IDS
from byron.classes.individual import Individual
from byron.classes.node import NODE_ZERO, Node
from byron.classes.node_reference import NodeReference
from byron.classes.parameter import ParameterFrameABC, ParameterSharedABC
from byron.classes.population import Population
from byron.ea.selection import tournament_selection
from byron.fitness import make_fitness
from byron.fitness.basic import Vector
from byron.global_symbols import SE_DIRECTORY
from byron.operators import frame_xovers, initializers, macro_bunch_xovers
from byron.operators.initializers import generate_individual, random_individual
from byron.tools.graph import get_node_parameters, get_successors
from byron.user_messages import ByronError, ByronOperatorFailure

GENOME_LENGTH = 16


def known_bug(
    bug_id: str, raises: type[BaseException] | tuple[type[BaseException], ...] | None = None
) -> pytest.MarkDecorator:
    """Marks a test as a strict expected failure caused by a known bug."""
    return pytest.mark.xfail(strict=True, raises=raises, reason=f"known bug {bug_id} (see extras/known-bugs.md)")


@byron.fitness_function
def onemax(phenotype: str) -> float:
    """Counts the ones in the phenotype."""
    return float(sum(b == '1' for b in phenotype))


@pytest.fixture(scope='module')
def onemax_frame() -> type:
    """A single macro holding a binary string."""
    return byron.g.sequence([byron.g.macro('{v}', v=byron.g.array_parameter('01', GENOME_LENGTH))])


@pytest.fixture(scope='module')
def evaluator() -> byron.evaluator.PythonEvaluator:
    return byron.evaluator.PythonEvaluator(onemax, strip_phenotypes=True)


@pytest.fixture(scope='module')
def population(onemax_frame: type, evaluator: byron.evaluator.PythonEvaluator) -> Population:
    """An evaluated population of five individuals."""
    byron.rrandom.seed(42)
    return byron.ea.simple_ea(
        onemax_frame, evaluator, parameters={'mu': 5, 'lambda_': 5, 'max_generation': 2}, max_fitness=16.0
    )


@pytest.fixture(scope='module')
def jumps() -> list[Individual]:
    """Random assembly-like programs with local jumps."""
    add = byron.g.macro('add {r}', r=byron.g.integer_parameter(0, 8))
    jmp = byron.g.macro('jmp {t}', t=byron.g.local_reference(backward=True, loop=False, forward=True))
    top_frame = byron.g.sequence([byron.g.bunch([add, jmp], size=(6, 20))])
    byron.rrandom.seed(3)
    return [generate_individual(top_frame=top_frame) for _ in range(10)]


@pytest.fixture(scope='module')
def procedures() -> list[Individual]:
    """Random programs made of procedures, each with local jumps."""
    add = byron.g.macro('add {r}', r=byron.g.integer_parameter(0, 8))
    jmp = byron.g.macro('jmp {t}', t=byron.g.local_reference(backward=True, loop=False, forward=True))
    procedure = byron.g.sequence([byron.g.bunch([add, jmp], size=(3, 8)), byron.g.macro('ret')])
    top_frame = byron.g.sequence([procedure, procedure, procedure])
    byron.rrandom.seed(3)
    return [generate_individual(top_frame=top_frame) for _ in range(10)]


# =[ Critical ]===============================================================


def test_c1_macro_bunch_crossover_with_references(jumps: list[Individual]) -> None:
    errors, offspring = [], []
    for k in range(20):
        try:
            offspring += macro_bunch_xovers.macro_bunch_one_cut_different_exact(jumps[k % 10], jumps[(k + 1) % 10])
        except Exception as error:  # anything but ByronOperatorFailure escapes
            errors.append(error)
    assert not errors
    assert offspring


def test_c1_swap_frame_with_references(procedures: list[Individual]) -> None:
    offspring = []
    for k in range(20):
        offspring += frame_xovers.swap_frame_any(procedures[k % 10], procedures[(k + 1) % 10])
    assert offspring
    assert all(i.valid for i in offspring)


def test_c2_simple_ea_without_max_fitness(onemax_frame: type, evaluator: byron.evaluator.PythonEvaluator) -> None:
    byron.rrandom.seed(42)
    population = byron.ea.simple_ea(onemax_frame, evaluator, parameters={'mu': 5, 'lambda_': 5, 'max_generation': 2})
    assert population.generation == 2


def test_c3_simple_ea_with_lifespan(onemax_frame: type, evaluator: byron.evaluator.PythonEvaluator) -> None:
    byron.rrandom.seed(42)
    byron.ea.simple_ea(
        onemax_frame,
        evaluator,
        parameters={'mu': 5, 'lambda_': 10, 'max_generation': 10},
        max_fitness=16.0,
        lifespan=1,
    )


# =[ High ]===================================================================


def _body(individual: Individual) -> str:
    """The phenotype without the header, which holds the time of the dump."""
    return individual.create_phenotype({'$dump_header': False})


def _expression(depth_limit: int | None) -> type:
    """The recursive grammar of the `bnf` docstring."""
    var = byron.g.macro('{v}', v=byron.g.choice_parameter(['x', 'y', 'z']))
    num = byron.g.macro('{n}', n=byron.g.integer_parameter(0, 1000))
    op = byron.g.macro('{o}', o=byron.g.choice_parameter(['+', '-', '*', '/']))
    term = byron.g.alternative([var, num])
    return byron.g.bnf(
        [[term], [op, byron.g.SELF, byron.g.SELF]], extra_parameters={'_text_after_macro': ' '}, depth_limit=depth_limit
    )


@pytest.mark.paranoia
def test_h1_recursive_bnf_is_limited() -> None:
    byron.rrandom.seed(42)
    assert all(generate_individual(top_frame=_expression(20)).valid for _ in range(300))
    # with a limit of 1, the rule cannot contain itself: only terms remain
    shallow = _expression(1)
    assert all(re.fullmatch(r'([xyz]|\d+) ', _body(generate_individual(top_frame=shallow))) for _ in range(20))
    with pytest.raises(AssertionError, match='invalid depth limit'):
        _expression(0)


def test_h3_shared_parameters_are_per_individual() -> None:
    shared = byron.g.make_shared_parameter(byron.g.integer_parameter(0, 1_000_000))
    macros = [byron.g.macro('a {x}', x=shared), byron.g.macro('b {x}', x=shared)]
    top_frame = byron.g.sequence([byron.g.bunch(macros, size=(3, 5))])

    def values(individual: Individual) -> set:
        return {p.value for p in individual.parameters if isinstance(p, ParameterSharedABC)}

    byron.rrandom.seed(42)
    first, second = generate_individual(top_frame=top_frame), generate_individual(top_frame=top_frame)
    assert len(values(first)) == len(values(second)) == 1 and values(first) != values(second)
    before = _body(first)
    child = first.clone
    next(p for p in child.parameters if isinstance(p, ParameterSharedABC) and p.is_owner).mutate()
    assert len(values(child)) == 1 and values(child) != values(first)
    assert _body(first) == before
    copy = Individual(top_frame)
    copy.from_json(json.loads(json.dumps(first.to_json())))
    assert values(copy) == values(first) and _body(copy) == before


def test_h4_user_operators_are_used(onemax_frame: type, evaluator: byron.evaluator.PythonEvaluator) -> None:
    builtin = byron.status.get_operators()

    @byron.genetic_operator(num_parents=1)
    def user_mutation(parent: Individual, strength: float = 1.0) -> list[Individual]:
        return byron.op.parameter_mutation_array(parent, strength=strength)

    assert byron.status.get_operators() == [*builtin, user_mutation]  # built-ins keep their order
    assert 'user_mutation' in byron.registered.genetic_operators.keys()
    assert 'onemax' in byron.registered.fitness_functions.keys()
    byron.rrandom.seed(42)
    byron.ea.simple_ea(onemax_frame, evaluator, parameters={'mu': 5, 'lambda_': 10, 'max_generation': 5})
    assert user_mutation.stats.calls > 0


# =[ Medium ]=================================================================


def test_m1_numpy_fitness() -> None:
    assert make_fitness(np.int64(3)) == make_fitness(3)


def test_m1_string_fitness_is_rejected() -> None:
    with pytest.raises(TypeError):
        make_fitness('12')


def test_m5_array_parameter_with_separator() -> None:
    parameter = byron.g.array_parameter('01', 4, sep=' ')()
    assert parameter.is_correct('0 1 0 1')


def test_m12_consecutive_runs_are_reproducible(onemax_frame: type, evaluator: byron.evaluator.PythonEvaluator) -> None:
    # simple_ea resets the statistics of the operators when it starts: they
    # steered the choice of the operators and drifted from run to run. The
    # header is left out, since it holds the time of the dump
    phenotypes = []
    for _ in range(6):
        byron.rrandom.seed(42)
        population = byron.ea.simple_ea(
            onemax_frame, evaluator, parameters={'mu': 5, 'lambda_': 10, 'max_generation': 10}, max_fitness=16.0
        )
        phenotypes.append([i.create_phenotype({'$dump_header': False}) for i in population.individuals])
    assert all(p == phenotypes[0] for p in phenotypes)


def test_m2_target_of_another_fitness_type(onemax_frame: type, evaluator: byron.evaluator.PythonEvaluator) -> None:
    # the fitness function returns a float, a Scalar, and 12 is an int
    byron.rrandom.seed(42)
    population = byron.ea.simple_ea(
        onemax_frame, evaluator, parameters={'mu': 5, 'lambda_': 10, 'max_generation': 100}, max_fitness=12
    )
    assert float(population[0].fitness) >= 12 and population.generation < 100


def test_m2_target_of_a_reversed_fitness(onemax_frame: type) -> None:
    @byron.fitness_function(type_=byron.fit.reverse_fitness(byron.fit.Scalar))
    def zeros(phenotype: str) -> float:
        return float(sum(b == '0' for b in phenotype))

    minimizer = byron.evaluator.PythonEvaluator(zeros, strip_phenotypes=True)
    byron.rrandom.seed(42)
    population = byron.ea.simple_ea(
        onemax_frame, minimizer, parameters={'mu': 5, 'lambda_': 10, 'max_generation': 100}, max_fitness=4
    )
    assert float(population[0].fitness) <= 4 and population.generation < 100


@pytest.mark.skipif(not byron.global_symbols.paranoia_mode, reason="the check is an assert")
def test_m2_target_fitness_of_another_type(onemax_frame: type, evaluator: byron.evaluator.PythonEvaluator) -> None:
    with pytest.raises(AssertionError, match='expected a Scalar'):
        byron.ea.simple_ea(
            onemax_frame,
            evaluator,
            parameters={'mu': 5, 'lambda_': 5, 'max_generation': 2},
            max_fitness=make_fitness(16),
        )


def _failing_population(top_frame: type) -> Population:
    """A population of three individuals still to be evaluated."""
    byron.rrandom.seed(42)
    population = Population(top_frame)
    population += [generate_individual(top_frame=top_frame) for _ in range(3)]
    return population


def _script(tmp_path: Path, body: str) -> str:
    """An executable shell script in `tmp_path`."""
    script = tmp_path / 'fitness.sh'
    script.write_text(f'#!/bin/sh\n{body}\n', encoding='utf-8')
    script.chmod(0o755)
    return str(script)


@pytest.mark.skipif(sys.platform == 'win32', reason="needs a POSIX shell")
def test_m6_failing_script_evaluator(onemax_frame: type, tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.chdir(tmp_path)
    script = _script(tmp_path, 'exit 1')
    with pytest.raises(ValueError, match='default_result'):
        byron.evaluator.PopulationScriptEvaluator(script)(_failing_population(onemax_frame))
    assert list(tmp_path.glob('phenotype_*')) == []
    population = _failing_population(onemax_frame)
    byron.evaluator.PopulationScriptEvaluator(script, default_result='-1')(population)
    assert all(float(i.fitness) == -1 for i in population.individuals)
    # one line of results for three individuals
    population = _failing_population(onemax_frame)
    byron.evaluator.PopulationScriptEvaluator(_script(tmp_path, 'echo 1'), default_result='-1')(population)
    assert all(float(i.fitness) == -1 for i in population.individuals)


@pytest.mark.skipif(sys.platform == 'win32', reason="needs a POSIX shell")
def test_m6_timeout_of_parallel_script_evaluator(onemax_frame: type, tmp_path: Path) -> None:
    script = _script(tmp_path, 'sleep 5; echo 1')
    population = _failing_population(onemax_frame)
    byron.evaluator.ParallelScriptEvaluator(script, 'phenotype.txt', timeout=1, default_result='-1')(population)
    assert all(float(i.fitness) == -1 for i in population.individuals)


@pytest.mark.skipif(shutil.which('make') is None, reason="needs make")
def test_m6_failing_makefile_evaluator(onemax_frame: type, tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.chdir(tmp_path)
    (tmp_path / 'Makefile').write_text('all:\n\t@exit 1\n', encoding='utf-8')
    with pytest.raises(ValueError, match='default_result'):
        byron.evaluator.MakefileEvaluator('phenotype.txt')(_failing_population(onemax_frame))
    population = _failing_population(onemax_frame)
    byron.evaluator.MakefileEvaluator('phenotype.txt', default_result='-1')(population)
    assert all(float(i.fitness) == -1 for i in population.individuals)


def test_m8_simple_ea_without_max_generation(onemax_frame: type, evaluator: byron.evaluator.PythonEvaluator) -> None:
    """A run stopped only by a stopper; the Estimator needed a horizon."""
    byron.rrandom.seed(42)
    population = byron.ea.simple_ea(
        onemax_frame,
        evaluator,
        stopper=lambda p: p.generation >= 3,
        parameters={'mu': 5, 'lambda_': 5, 'max_generation': None},
        checkpoint_file=None,
    )
    assert population.generation == 3


def test_m9_individuals_without_lineage(onemax_frame: type) -> None:
    byron.rrandom.seed(42)
    individual = generate_individual(onemax_frame)  # positional: no top frame among the parents
    assert individual.lineage.parents == ()
    individual.fitness = make_fitness(1.0)
    clone = individual.clone  # no operator
    clone.finalize()
    clone.fitness = make_fitness(2.0)
    assert str(clone.lineage).startswith('None(')
    built = Individual(onemax_frame)  # no lineage at all
    built.finalize()
    built.fitness = make_fitness(3.0)


def test_m23_success_needs_every_parent(onemax_frame: type) -> None:
    @byron.genetic_operator(num_parents=2)
    def take_first(parent1: Individual, parent2: Individual, strength: float = 1.0) -> list[Individual]:
        # a new individual, since a copy of a parent would be a no-op, which
        # the wrapper drops
        return [generate_individual(top_frame=parent1.top_frame)]

    byron.rrandom.seed(42)
    parent1, parent2 = generate_individual(top_frame=onemax_frame), generate_individual(top_frame=onemax_frame)
    parent1.fitness, parent2.fitness = make_fitness(10.0), make_fitness(0.0)
    stats = take_first.stats
    for value, successes, failures in [(5.0, 0, 0), (10.0, 0, 0), (0.0, 0, 0), (11.0, 1, 0), (-1.0, 1, 1)]:
        (child,) = take_first(parent1, parent2)
        child.fitness = make_fitness(value)  # between, equal to one, above both, below both
        assert (stats.successes, stats.failures) == (successes, failures), value


# =[ Low ]====================================================================


def test_l2_fractional_tournament_size(population: Population) -> None:
    assert tournament_selection(population, tournament_size=1.5) in population.individuals


def test_l6_counters_survive_a_checkpoint(onemax_frame: type, population: Population, tmp_path: Path) -> None:
    path = tmp_path / 'checkpoint.json'
    byron.checkpoint.save_checkpoint(population, path)
    process = IDS._counters
    IDS._counters = defaultdict(int)  # a new process starts from zero
    try:
        loaded = byron.checkpoint.load_checkpoint(path, onemax_frame)
        nodes = {n for _, i in loaded for n in i.genome}
        assert Node() > max(nodes)
        assert Individual(onemax_frame).id > max(i.id for _, i in loaded)
        assert IDS.last('parameter') > 0
    finally:
        # back to the process counters, past every id given meanwhile
        for key, value in IDS._counters.items():
            process[key] = max(process[key], value)
        IDS._counters = process


def test_l13_new_macros_may_be_last() -> None:
    line = byron.g.macro('nop {n}', n=byron.g.integer_parameter(0, 10))
    top_frame = byron.g.sequence([byron.g.bunch([line], size=(2, 20))])
    byron.rrandom.seed(42)
    parent = generate_individual(top_frame=top_frame)
    positions = set()
    for _ in range(100):
        for child in byron.op.add_macro_to_bunch(parent):
            bunch = next(n for n in child.genome if isinstance(child.genome.nodes[n]['_selement'], MacroBunch))
            successors = list(get_successors(NodeReference(child.genome, bunch)))
            new = max(successors)  # the clone relabels the nodes, then the new macro is unrolled
            positions.add('last' if successors.index(new) == len(successors) - 1 else 'other')
    assert positions == {'last', 'other'}


def test_l16_header_timestamp(monkeypatch: pytest.MonkeyPatch) -> None:
    individual = random_individual(top_frame=byron.g.sequence([byron.g.macro('nop')]))[0]
    for moment in [datetime(2026, 12, 17, 10, 0, 0), datetime(2026, 12, 18, 11, 30, 5)]:
        monkeypatch.setattr(readymade_macros, 'datetime', type('Clock', (), {'today': staticmethod(lambda: moment)}))
        assert individual.create_phenotype().splitlines()[0].endswith(f"on {moment:%d-%b-%Y} at {moment:%H:%M:%S}")


def test_l16_describe_counts_macros() -> None:
    individual = random_individual(top_frame=byron.g.sequence([byron.g.macro('a'), byron.g.macro('b')]))[0]
    assert '1 frame and 2 macros' in individual.describe(include_fitness=False)


def test_l16_plots_read_left_to_right_top_to_bottom() -> None:
    G = nx.DiGraph([(NODE_ZERO, 1), (1, 2), (1, 3)])
    # the preorder 0, 1, 2, 3 goes left and up
    pos = {NODE_ZERO: np.array([3.0, 0.0]), 1: np.array([2.0, 1.0]), 2: np.array([1.0, 2.0]), 3: np.array([0.0, 2.0])}
    patch_pos(G, pos)
    assert pos[NODE_ZERO][0] < pos[1][0] < pos[2][0] < pos[3][0]
    assert pos[NODE_ZERO][1] > pos[1][1] > pos[2][1]


def test_l9_fitness_paranoia_checks() -> None:
    assert make_fitness(1.0).run_paranoia_checks()


@known_bug('L10')
def test_l10_vector_multiplication() -> None:
    assert isinstance(Vector([1.0, 2.0]) * 2, Vector)


@pytest.mark.parametrize(
    'alternatives', [['a', 'b'], ('a', 'b'), 'ab', {'a', 'b'}, frozenset('ab'), {'a': 1, 'b': 2}.keys()]
)
def test_l11_choice_parameter_from_any_collection(alternatives: Collection[object]) -> None:
    """A choice parameter takes the alternatives of any collection, sets too."""
    parameter = byron.g.choice_parameter(alternatives)()
    parameter.mutate()
    assert parameter.value in {'a', 'b'}


def test_l7_size_of_an_individual(capsys: pytest.CaptureFixture[str]) -> None:
    top_frame = byron.g.sequence([byron.g.macro('a {n}', n=byron.g.integer_parameter(0, 10)), byron.g.macro('b')])
    individual = generate_individual(top_frame=top_frame)
    assert individual.size > sys.getsizeof(individual) + sys.getsizeof(individual.genome.nodes[NODE_ZERO]['_selement'])
    byron.estimate_size(individual)
    byron.estimate_size(top_frame)
    assert re.fullmatch(r'(≈\d+(Ki)?B\n){2}', capsys.readouterr().out)


def test_l18_baptize_keeps_se_directory() -> None:
    frame = byron.g.sequence([byron.g.macro('a')], name='test_l18.before')
    other = byron.g.sequence([byron.g.macro('b')], name='test_l18.other')
    frame.baptize('test_l18.after')
    assert frame in SE_DIRECTORY and 'test_l18.after' in SE_DIRECTORY
    assert 'test_l18.before' not in SE_DIRECTORY
    frame.baptize('test_l18.after')  # its own name again
    with pytest.raises(ByronError, match="'test_l18.other' is already taken"):
        frame.baptize('test_l18.other')
    assert frame == 'test_l18.after' and other in SE_DIRECTORY


def test_l32_validity_is_checked_after_the_discard() -> None:
    # the old tree of a frame parameter counted for `max_instances` until the
    # discard, so no mutation of a frame parameter could succeed
    leaf = byron.g.sequence([byron.g.macro('{v}', v=byron.g.integer_parameter(0, 1_000_000))], max_instances=2)
    top_frame = byron.g.sequence(
        [
            byron.g.macro('a = {e}', e=byron.g.frame_parameter(leaf)),
            byron.g.macro('b = {e}', e=byron.g.frame_parameter(leaf)),
        ]
    )

    @byron.genetic_operator(num_parents=1)
    def renew_tree(parent: Individual, strength: float = 1.0) -> list[Individual]:
        offspring = parent.clone
        (parameter, *_) = [p for _, p in get_node_parameters(offspring.genome) if isinstance(p, ParameterFrameABC)]
        parameter.mutate(1.0)
        return [offspring]

    byron.rrandom.seed(42)
    parent = generate_individual(top_frame=top_frame)
    (child,) = renew_tree(parent)
    assert child.valid and child.create_phenotype() != parent.create_phenotype()


def _hopeless(kind: str) -> tuple[type, str]:
    """A grammar that gives no valid individual, and the reason, as a regex."""
    if kind == 'recursion':
        top_frame = byron.g.bnf([[byron.g.SELF, byron.g.macro('m')]])  # every production is recursive
        return top_frame, 'nested more than'
    inner = byron.g.sequence([byron.g.macro('a')], max_instances=1)
    top_frame = byron.g.sequence([inner, inner])  # always two instances
    return top_frame, r'_check_instances_number\(max_instances=1\)'


@pytest.mark.parametrize('kind', ['recursion', 'check'])
def test_l33_generate_individual_gives_up(kind: str, monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(initializers, 'MAX_ATTEMPTS', 50)
    top_frame, reason = _hopeless(kind)
    with pytest.raises(ByronError, match=f"no valid individual .* in 50 attempts.*{reason}"):
        generate_individual(top_frame=top_frame)


@pytest.mark.parametrize('kind', ['recursion', 'check'])
def test_l33_random_individual_aborts_with_its_reason(kind: str) -> None:
    top_frame, reason = _hopeless(kind)
    reset_operator_statistics()
    random_individual.abort_reasons.clear()
    assert random_individual(top_frame=top_frame) == []
    assert random_individual.stats.aborts == 1
    ((message, count),) = random_individual.abort_reasons.items()
    assert count == 1 and re.search(reason, message)


def test_l33_simple_ea_gives_up(
    onemax_frame: type, evaluator: byron.evaluator.PythonEvaluator, monkeypatch: pytest.MonkeyPatch
) -> None:
    monkeypatch.setattr(importlib.import_module('byron.ea.simple_ea'), 'MAX_ATTEMPTS', 20)

    @byron.genetic_operator(num_parents=None)
    def never(top_frame: type) -> list[Individual]:
        raise ByronOperatorFailure("no luck")

    with pytest.raises(ByronError, match="no valid individual in 20 calls in a row.*was: no luck"):
        byron.ea.simple_ea(
            onemax_frame,
            evaluator,
            parameters={'mu': 5, 'lambda_': 5, 'max_generation': 2},
            operators=[never, byron.op.parameter_mutation_any],
        )


def test_l34_resume_takes_the_extra_parameters_of_the_call(
    onemax_frame: type, evaluator: byron.evaluator.PythonEvaluator, tmp_path: Path
) -> None:
    path = tmp_path / 'checkpoint_{generation}.json'
    run = dict(max_fitness=17.0, checkpoint_file=path)
    byron.rrandom.seed(42)
    byron.ea.simple_ea(
        onemax_frame,
        evaluator,
        population_extra_parameters={'_text_before_macro': 'A: '},
        parameters={'mu': 4, 'lambda_': 4, 'max_generation': 2},
        **run,
    )
    population = byron.ea.simple_ea(
        onemax_frame,
        evaluator,
        population_extra_parameters={'_text_before_macro': 'B: '},
        resume=True,
        parameters={'mu': 4, 'lambda_': 4, 'max_generation': 4},
        **run,
    )
    assert all('\nB: ' in population.dump_individual(i) for i in range(len(population)))


def test_l34_unsaved_extra_parameters_are_reported(onemax_frame: type) -> None:
    population = Population(onemax_frame, extra_parameters={'_text_before_macro': ['not', 'json']})
    with pytest.warns(UserWarning, match="_text_before_macro are not saved"):
        population.to_json()
    with warnings.catch_warnings():
        warnings.simplefilter('error')
        population.to_json()  # once


@pytest.mark.parametrize('value', [[1], {'a': 1}, {1}, (1, [2])])
def test_l22_macro_accepts_unhashable_extra_parameters(value: object) -> None:
    assert byron.g.macro('l22', _foo=value).EXTRA_PARAMETERS == {'_foo': value}
    assert byron.g.macro('l22', _foo=1) is byron.g.macro('l22', _foo=1)


@known_bug('M25', raises=RecursionError)
def test_m25_as_text_gives_up_on_an_unsatisfiable_grammar(monkeypatch: pytest.MonkeyPatch) -> None:
    """`as_text` gives up when the grammar cannot produce an individual."""
    calls = 0

    def limited_random_individual(top_frame: type) -> list[Individual]:
        """Fails like the initializer, and stops the endless loop."""
        nonlocal calls
        calls += 1
        if calls > 100:
            raise RecursionError("endless loop")
        return []

    monkeypatch.setattr(initializers, 'MAX_ATTEMPTS', 50)
    monkeypatch.setattr('byron.show_element.random_individual', limited_random_individual, raising=False)
    bunch = byron.g.bunch(['nop'], size=2)
    bunch.add_node_check(lambda node: False)
    with pytest.raises(ByronError):
        byron.as_text(byron.g.sequence([bunch]))


@pytest.mark.skipif(sys.platform == 'win32', reason="needs a shell script")
@known_bug('M26', raises=FileNotFoundError)
def test_m26_parallel_script_with_a_relative_path(
    onemax_frame: type, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """`ParallelScriptEvaluator` finds a script in the working directory."""
    script = tmp_path / 'run.sh'
    script.write_text('#!/bin/sh\necho 1\n', encoding='utf-8')
    script.chmod(0o755)
    monkeypatch.chdir(tmp_path)
    population = Population(onemax_frame)
    population += [generate_individual(onemax_frame)]
    byron.evaluator.ParallelScriptEvaluator('./run.sh', 'phenotype.txt')(population)
    assert float(population[0].fitness) == 1.0
