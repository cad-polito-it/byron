# This file is part of Byron v0.8 <https://pypi.org/project/byron/>
# Copyright (c) 2023-26 Giovanni Squillero and Alberto Tonda
# SPDX-License-Identifier: Apache-2.0

"""Tests for the checkpoints (`byron.ea.checkpoint`)."""

import gzip
import json
import logging
import re
from pathlib import Path

import pytest
from conftest import reset_operator_statistics

import byron
from byron.classes import jsonable
from byron.classes.individual import Individual
from byron.classes.jsonable import SerializationError
from byron.classes.node import Node
from byron.classes.population import POPULATION_FORMAT, Population
from byron.ea.checkpoint import load_checkpoint, save_checkpoint
from byron.ea.operator_picker import OperatorPicker
from byron.ea.parameter_picker import ParameterPicker
from byron.fitness.basic import Float, Integer, Lexicographic, Scalar, Vector, fitness_from_json
from byron.fitness.reverse import reverse_fitness
from byron.global_symbols import DEFAULT_OPTIONS, LINK
from byron.registry import operator_key
from byron.user_messages import ByronError

EAS = ['simple_ea']


def make_grammar(text: str = 'add {c} {r:.3f} {k}') -> type:
    """A grammar with every kind of parameter, and references."""
    var = byron.g.macro('var {_node}', _label='')
    add = byron.g.macro(
        text,
        c=byron.g.choice_parameter(['x', 'y', 'z']),
        r=byron.g.float_parameter(-1, 1),
        k=byron.g.array_parameter('01', 6),
    )
    jmp = byron.g.macro('jmp {t}', t=byron.g.local_reference(backward=True, loop=False, forward=True))
    use = byron.g.macro(
        'use {v} {a}', v=byron.g.global_reference(var, creative_zeal=1), a=byron.g.array_parameter(range(0, 9), 3)
    )
    either = byron.g.macro('or {v}', v=byron.g.integer_parameter(0, 9) | byron.g.float_parameter(0, 1))
    return byron.g.sequence(
        [
            byron.g.bunch([var], size=2),
            byron.g.bunch([add, jmp, use, either | 'nop'], size=(3, 8)),
            either + 'end' | byron.g.sequence(['end']),
        ]
    )


def make_plain_grammar() -> type:
    """A grammar without references."""
    num = byron.g.macro('int {v}', v=byron.g.integer_parameter(0, 256))
    bits = byron.g.macro('bits {b}', b=byron.g.array_parameter('01', 8))
    sub = byron.g.sequence([byron.g.bunch([bits, num], size=(1, 4))])
    return byron.g.sequence([byron.g.bunch([bits, num], size=(3, 10)), byron.g.bunch([sub], size=(1, 4))])


@byron.fitness_function
def lexicographic_fitness(text: str) -> list[float]:
    """Many ones, then short."""
    return [float(text.count('1')), float(-len(text))]


@byron.fitness_function
def ones(text: str) -> float:
    """The number of ones."""
    return float(text.count('1'))


def phenotypes(population: Population) -> list[str]:
    """The phenotypes, without the header, which holds a timestamp."""
    return [
        i.create_phenotype(population.population_extra_parameters).split('\n', 1)[1] for i in population.individuals
    ]


@pytest.fixture(scope='module')
def run() -> tuple[type, Population]:
    """A short run on the grammar with references, with every operator."""
    byron.logging.set_level(byron.logging.WARNING)
    top_frame = make_grammar()
    operators = byron.status.get_operators()
    reset_operator_statistics()
    byron.rrandom.seed(42)
    population = byron.ea.simple_ea(
        top_frame,
        byron.evaluator.PythonEvaluator(lexicographic_fitness, strip_phenotypes=True),
        parameters={'mu': 8, 'lambda_': 6, 'max_generation': 3},
        max_fitness=[99.0, 0.0],
        operators=operators,
    )
    return top_frame, population


@pytest.mark.parametrize('name', ['checkpoint.json', 'checkpoint.json.gz'])
def test_round_trip(name: str, run: tuple[type, Population], tmp_path: Path) -> None:
    top_frame, population = run
    save_checkpoint(population, tmp_path / name)
    loaded = load_checkpoint(tmp_path / name, top_frame)
    assert loaded.generation == population.generation
    assert phenotypes(loaded) == phenotypes(population)
    for original, copy in zip(population.individuals, loaded.individuals, strict=True):
        assert copy.id == original.id
        assert type(copy.fitness) is type(original.fitness) and copy.fitness == original.fitness
        assert (copy.age.birth, copy.age.apparent_age) == (original.age.birth, original.age.apparent_age)
        assert copy.lineage.operator is original.lineage.operator
        assert list(copy.genome) == list(original.genome)  # the same nodes, in the same order
        links = sorted((u, v) for u, v, d in original.genome.edges(data='_type') if d == LINK)
        assert sorted((u, v) for u, v, d in copy.genome.edges(data='_type') if d == LINK) == links
        assert copy.valid
        assert copy.signature == byron.g.signature(top_frame).digest
    assert any(i.lineage.parents for i in loaded.individuals)
    if name.endswith('.gz'):
        with gzip.open(tmp_path / name, 'rt', encoding='utf-8') as file:
            assert json.load(file)['format'] == POPULATION_FORMAT


def test_checkpoint_is_readable_json(run: tuple[type, Population], tmp_path: Path) -> None:
    _, population = run
    save_checkpoint(population, tmp_path / 'checkpoint.json')
    data = json.loads((tmp_path / 'checkpoint.json').read_text(encoding='utf-8'))
    assert data['grammar'] == byron.g.signature(population.top_frame).description
    assert [d['phenotype'] for d in data['individuals']] == [
        i.create_phenotype(population.population_extra_parameters, real_nodes=True) for i in population.individuals
    ]
    # always the whole state: grammar, population, parameters, run
    assert {'grammar', 'generation', 'extra_parameters', 'ea_state', 'individuals', 'state'} <= data.keys()


def test_checkpoint_has_no_option_to_leave_out_phenotypes(run: tuple[type, Population], tmp_path: Path) -> None:
    _, population = run
    with pytest.raises(TypeError):
        save_checkpoint(population, tmp_path / 'short.json', phenotypes=False)  # ty: ignore[unknown-argument]


@pytest.mark.parametrize(
    'fitness',
    [
        Scalar(1.5, rel_tol=0.1, abs_tol=0.01),
        Integer(7),
        Float(0.25),
        reverse_fitness(Scalar)(2.0),
        Lexicographic([1.0, 2.0]),
        Vector([Integer(1), reverse_fitness(Integer)(2)]),
    ],
    ids=lambda f: type(f).__qualname__,
)
def test_fitness_round_trip(fitness: byron.classes.fitness.FitnessABC) -> None:
    copy = fitness_from_json(json.loads(json.dumps(fitness.to_json())))
    assert type(copy) is type(fitness)
    assert not copy.is_distinguishable(fitness)
    if isinstance(fitness, Scalar):
        assert (copy._rel_tol, copy._abs_tol) == (fitness._rel_tol, fitness._abs_tol)


def test_unknown_fitness_cannot_be_saved() -> None:
    class Odd(Scalar):
        pass

    with pytest.raises(SerializationError, match='fitness of type'):
        Odd(1.0).to_json()


def test_failed_save_leaves_the_old_checkpoint(
    run: tuple[type, Population], tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    _, population = run
    path = tmp_path / 'checkpoint.json'
    save_checkpoint(population, path)
    good = path.read_bytes()

    def failing_dump(*args: object, **kwargs: object) -> None:
        raise SerializationError("can't save")

    monkeypatch.setattr(jsonable.json, 'dump', failing_dump)
    with pytest.raises(SerializationError):
        save_checkpoint(population, path)
    assert path.read_bytes() == good
    assert list(tmp_path.iterdir()) == [path]  # no temporary file left


def test_not_a_checkpoint(run: tuple[type, Population], tmp_path: Path) -> None:
    top_frame, _ = run
    (tmp_path / 'other.json').write_text('{"format": "something else"}', encoding='utf-8')
    with pytest.raises(SerializationError, match='Not a serialized Byron population'):
        load_checkpoint(tmp_path / 'other.json', top_frame)


def test_different_grammar_warns(run: tuple[type, Population], tmp_path: Path) -> None:
    _, population = run
    save_checkpoint(population, tmp_path / 'checkpoint.json')
    # the same structure with another text: every individual is still valid
    with pytest.warns(UserWarning, match='grammar differs') as record:
        loaded = load_checkpoint(tmp_path / 'checkpoint.json', make_grammar('sum {c} {r:.3f} {k}'))
    assert "'add {c} {r:.3f} {k}' → 'sum {c} {r:.3f} {k}'" in str(record[0].message)
    assert len(loaded) == len(population)
    assert all(p.replace('add ', 'sum ') == q for p, q in zip(phenotypes(population), phenotypes(loaded)))


def test_incompatible_grammar_drops_individuals(run: tuple[type, Population], tmp_path: Path) -> None:
    _, population = run
    save_checkpoint(population, tmp_path / 'checkpoint.json')
    other = byron.g.sequence([byron.g.bunch([byron.g.macro('nop')], size=(3, 8))])
    with pytest.warns(UserWarning) as record:
        loaded = load_checkpoint(tmp_path / 'checkpoint.json', other)
    messages = [str(w.message) for w in record]
    assert any('grammar differs' in m for m in messages)
    assert any(f'{len(population)} of {len(population)} individuals' in m for m in messages)
    assert len(loaded) == 0


def test_state_is_restored(run: tuple[type, Population], tmp_path: Path) -> None:
    top_frame, population = run
    save_checkpoint(population, tmp_path / 'checkpoint.json')
    expected = [byron.rrandom.random_float() for _ in range(5)]
    stats = byron.operators.mutations.parameter_mutation_any.stats
    saved_stats = (stats.calls, stats.offspring)
    reset_operator_statistics()

    loaded = load_checkpoint(tmp_path / 'checkpoint.json', top_frame)
    assert [byron.rrandom.random_float() for _ in range(5)] == expected
    stats = byron.operators.mutations.parameter_mutation_any.stats
    assert (stats.calls, stats.offspring) == saved_stats
    # new nodes and individuals never collide with the loaded ones
    assert Node() > max(n for i in loaded.individuals for n in i.genome)
    assert Individual(top_frame).id > max(i.id for i in loaded.individuals)


def test_state_is_not_restored_on_request(run: tuple[type, Population], tmp_path: Path) -> None:
    top_frame, population = run
    save_checkpoint(population, tmp_path / 'checkpoint.json')
    byron.rrandom.seed(7)
    expected = [byron.rrandom.random_float() for _ in range(5)]
    byron.rrandom.seed(7)
    load_checkpoint(tmp_path / 'checkpoint.json', top_frame, restore_state=False)
    assert [byron.rrandom.random_float() for _ in range(5)] == expected


def draws(n: int = 10) -> list:
    """A sample of every kind of draw of `rrandom`, uniform and Gaussian."""
    r = byron.rrandom
    sample = list()
    for _ in range(n):
        items = list(range(8))
        r.shuffle(items)
        sample += [
            r.random_float(),
            r.random_float(-1, 1, loc=0.2, strength=0.5),
            r.random_int(0, 100),
            r.random_int(0, 100, loc=50, strength=0.3),
            r.choice('abcdefgh'),
            r.choice('abcdefgh', loc=3, strength=0.4),
            r.boolean(),
            r.boolean(p_true=0.3),
            r.weighted_choice('abc', [0.2, 0.3, 0.5]),
            items,
        ]
    return sample


def scramble() -> None:
    """Moves `rrandom` to a state with a Gaussian value cached.

    `random.Random.gauss` computes two values at a time and caches the second
    one in the state: a restored generator must keep it, or the next Gaussian
    draw would differ.
    """
    byron.rrandom.seed(1234)
    draws(3)
    while byron.rrandom.state[0][2] is None:
        byron.rrandom.random_float(loc=0.5, strength=0.5)


def live_state() -> dict:
    """The state of `rrandom`, as it reads back from a JSON file."""
    return json.loads(json.dumps(byron.rrandom.to_json()))


def test_saving_leaves_the_random_engine_alone(run: tuple[type, Population], tmp_path: Path) -> None:
    """Saving draws no random number, so it cannot change the run."""
    _, population = run
    scramble()
    before = byron.rrandom.state
    save_checkpoint(population, tmp_path / 'checkpoint_{generation}.json')
    save_checkpoint(population, tmp_path / 'checkpoint.json.gz')
    assert byron.rrandom.state == before


@pytest.mark.parametrize('name', ['checkpoint.json', 'checkpoint.json.gz'])
def test_random_engine_is_fully_restored(name: str, run: tuple[type, Population], tmp_path: Path) -> None:
    """The saved state is exact; the restored engine draws the same values."""
    top_frame, population = run
    scramble()
    before = byron.rrandom.state
    save_checkpoint(population, tmp_path / name)
    expected = draws()

    byron.rrandom.seed(0)
    draws(2)
    load_checkpoint(tmp_path / name, top_frame)
    assert byron.rrandom.state == before  # generator, cached Gaussian value and calls
    assert draws() == expected


@pytest.mark.parametrize('name', ['simple_ea'])
def test_each_checkpoint_holds_the_live_random_state(name: str, tmp_path: Path) -> None:
    """At each generation, the saved state is the state of the engine."""
    template = tmp_path / 'checkpoint_{generation}.json'
    checked = list()

    def check(population: Population, generation: int) -> None:
        saved = json.loads((tmp_path / f'checkpoint_{generation}.json').read_text(encoding='utf-8'))
        checked.append(saved['state']['rrandom'] == live_state())

    byron.rrandom.seed(42)
    run_ea(name, make_plain_grammar(), 5, checkpoint_file=template, checkpoint_callback=check)
    assert len(checked) == 6 and all(checked)  # generations 0 to 5


@pytest.mark.parametrize('checkpoint_file', [None, False, ''])
def test_no_checkpoints(checkpoint_file: None | bool | str, tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    """`None`, `False` and the empty string all turn off the checkpoints."""
    monkeypatch.chdir(tmp_path)
    run_ea(EAS[0], make_plain_grammar(), 2, checkpoint_file=checkpoint_file)
    assert list(tmp_path.iterdir()) == []


@pytest.mark.parametrize('name', EAS)
def test_checkpoints_do_not_change_the_run(name: str, tmp_path: Path) -> None:
    """A run that saves checkpoints is identical to one that does not.

    The runs leave the random engine in the same state, call counter included.
    """
    top_frame = make_plain_grammar()
    results = list()
    for checkpoint_file in [None, tmp_path / 'checkpoint_{generation}.json']:
        reset_operator_statistics()
        byron.rrandom.seed(42)
        population = run_ea(name, top_frame, 6, checkpoint_file=checkpoint_file)
        results.append((phenotypes(population), [i.fitness for i in population.individuals], byron.rrandom.state))
    assert results[0] == results[1]
    assert [f.name for f in tmp_path.iterdir()] == ['checkpoint_6.json']


def run_ea(name: str, top_frame: type, generations: int, *, stop_at: int | None = None, **kwargs: object) -> Population:
    """Runs an EA on a grammar for some generations.

    With `stop_at`, the run stops early, through a stopper.
    """
    if stop_at is not None:
        kwargs['stopper'] = lambda p: p.generation >= stop_at
    # the header holds the time of the dump, which has ones
    evaluator = byron.evaluator.PythonEvaluator(ones, strip_phenotypes=True)
    return getattr(byron.ea, name)(
        top_frame,
        evaluator,
        parameters={'mu': 6, 'lambda_': 4, 'max_generation': generations},
        max_fitness=999.0,
        **kwargs,
    )


@pytest.mark.parametrize('name', EAS)
def test_resumed_run_equals_uninterrupted_run(name: str, tmp_path: Path) -> None:
    """Stopping at generation 4 and resuming gives the same population at 8."""
    top_frame = make_plain_grammar()
    reset_operator_statistics()
    byron.rrandom.seed(42)
    uninterrupted = run_ea(name, top_frame, 8)

    reset_operator_statistics()
    byron.rrandom.seed(42)
    path = tmp_path / 'checkpoint.json'
    run_ea(name, top_frame, 8, stop_at=4, checkpoint_file=path)
    assert json.loads(path.read_text(encoding='utf-8'))['generation'] == 4

    reset_operator_statistics()
    byron.rrandom.seed(0)  # the checkpoint restores the generator
    resumed = run_ea(name, top_frame, 8, checkpoint_file=path, resume=True)
    assert resumed.generation == uninterrupted.generation == 8
    assert phenotypes(resumed) == phenotypes(uninterrupted)
    assert [i.fitness for i in resumed.individuals] == [i.fitness for i in uninterrupted.individuals]
    assert json.loads(path.read_text(encoding='utf-8'))['generation'] == 8


@pytest.mark.parametrize('name', EAS)
def test_default_checkpoint(name: str, tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    """By default, a file per generation, and only the latest is kept."""
    monkeypatch.chdir(tmp_path)
    monkeypatch.setitem(DEFAULT_OPTIONS, '$checkpoint_file', 'checkpoint_{generation}.json')
    byron.rrandom.seed(42)
    run_ea(name, make_plain_grammar(), 3)
    assert [f.name for f in tmp_path.iterdir()] == ['checkpoint_3.json']
    assert json.loads((tmp_path / 'checkpoint_3.json').read_text(encoding='utf-8'))['generation'] == 3


@pytest.mark.parametrize('name', EAS)
def test_no_checkpoints_when_off(name: str, tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    """With `checkpoint_file=None`, nothing is saved, even with a default
    name."""
    monkeypatch.chdir(tmp_path)
    monkeypatch.setitem(DEFAULT_OPTIONS, '$checkpoint_file', 'checkpoint_{generation}.json')
    byron.rrandom.seed(42)
    run_ea(name, make_plain_grammar(), 3, checkpoint_file=None)
    assert list(tmp_path.iterdir()) == []


@pytest.mark.parametrize('name', ['simple_ea'])
def test_previous_checkpoint_is_deleted_after_saving(name: str, tmp_path: Path) -> None:
    """At the end of each generation, only the checkpoint just saved is left."""
    seen = list()
    byron.rrandom.seed(42)
    run_ea(
        name,
        make_plain_grammar(),
        4,
        checkpoint_file=tmp_path / 'checkpoint_{generation}.json',
        checkpoint_callback=lambda p, g: seen.append((g, sorted(f.name for f in tmp_path.iterdir()))),
    )
    assert seen and all(files == [f'checkpoint_{g}.json'] for g, files in seen)


@pytest.mark.parametrize('name', EAS)
def test_numbered_checkpoints_keep_only_the_latest(name: str, tmp_path: Path) -> None:
    byron.rrandom.seed(42)
    run_ea(name, make_plain_grammar(), 3, checkpoint_file=tmp_path / 'run_{generation}.json.gz')
    assert [f.name for f in tmp_path.iterdir()] == ['run_3.json.gz']


@pytest.mark.parametrize('name', EAS)
def test_new_run_removes_old_checkpoints(name: str, tmp_path: Path, caplog: pytest.LogCaptureFixture) -> None:
    """A run that does not resume deletes the checkpoints of its name, with
    an INFO message for each, and leaves the other files alone."""
    for old in ('run_7.json', 'run_12.json', 'other_3.json'):
        (tmp_path / old).write_text('{}', encoding='utf-8')
    byron.rrandom.seed(42)
    with caplog.at_level(logging.INFO, logger='byron'):
        run_ea(name, make_plain_grammar(), 2, checkpoint_file=tmp_path / 'run_{generation}.json')
    assert sorted(f.name for f in tmp_path.iterdir()) == ['other_3.json', 'run_2.json']
    removed = [r for r in caplog.records if r.levelno == logging.INFO and 'run_7.json' in r.getMessage()]
    assert len(removed) == 1


@pytest.mark.parametrize('name', EAS)
def test_resume_needs_a_checkpoint(name: str, tmp_path: Path) -> None:
    with pytest.raises(ByronError, match='No checkpoint to resume'):
        run_ea(name, make_plain_grammar(), 3, checkpoint_file=tmp_path / 'checkpoint.json', resume=True)


@pytest.mark.parametrize('name', EAS)
def test_resume_from_the_latest_numbered_checkpoint(name: str, tmp_path: Path) -> None:
    template = tmp_path / 'run_{generation}.json'
    byron.rrandom.seed(42)
    run_ea(name, make_plain_grammar(), 6, stop_at=2, checkpoint_file=template)
    assert [f.name for f in tmp_path.iterdir()] == ['run_2.json']
    resumed = run_ea(name, make_plain_grammar(), 6, checkpoint_file=template, resume=True)
    assert resumed.generation == 6
    assert [f.name for f in tmp_path.iterdir()] == ['run_6.json']  # the old one is gone


@pytest.mark.parametrize('name', EAS)
def test_resume_from_a_given_checkpoint(name: str, tmp_path: Path) -> None:
    byron.rrandom.seed(42)
    run_ea(name, make_plain_grammar(), 5, stop_at=2, checkpoint_file=tmp_path / 'first.json')
    resumed = run_ea(
        name, make_plain_grammar(), 5, checkpoint_file=tmp_path / 'second.json', resume=tmp_path / 'first.json'
    )
    assert resumed.generation == 5
    assert json.loads((tmp_path / 'second.json').read_text(encoding='utf-8'))['generation'] == 5


@pytest.mark.parametrize('name', EAS)
def test_no_checkpoint(name: str, tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.chdir(tmp_path)
    monkeypatch.setitem(DEFAULT_OPTIONS, '$checkpoint_file', 'checkpoint_{generation}.json')
    byron.rrandom.seed(42)
    run_ea(name, make_plain_grammar(), 2, checkpoint_file=None)
    assert list(tmp_path.iterdir()) == []


@pytest.mark.parametrize('name', EAS)
def test_failed_checkpoint_warns(name: str, tmp_path: Path) -> None:
    (tmp_path / 'file').write_text('', encoding='utf-8')
    with pytest.warns(RuntimeWarning, match='Failed to save checkpoint'):
        byron.rrandom.seed(42)
        path = tmp_path / 'file' / 'c.json'  # 'file' is not a directory
        population = run_ea(name, make_plain_grammar(), 1, checkpoint_file=path)
    assert population.generation == 1  # the run went on


def test_save_and_load_with_the_default_name(
    run: tuple[type, Population], tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    top_frame, population = run
    monkeypatch.chdir(tmp_path)
    save_checkpoint(population)
    assert [f.name for f in tmp_path.iterdir()] == [f'checkpoint_{population.generation}.json']
    assert phenotypes(load_checkpoint(None, top_frame)) == phenotypes(population)


def test_load_the_latest_numbered_checkpoint(run: tuple[type, Population], tmp_path: Path) -> None:
    top_frame, population = run
    save_checkpoint(population, tmp_path / 'run_{generation}.json')
    (tmp_path / 'run_1.json').write_text('{}', encoding='utf-8')  # an older generation, never read
    loaded = load_checkpoint(tmp_path / 'run_{generation}.json', top_frame)
    assert loaded.generation == population.generation


def test_load_needs_a_numbered_checkpoint(run: tuple[type, Population], tmp_path: Path) -> None:
    with pytest.raises(ByronError, match='No checkpoint to load'):
        load_checkpoint(tmp_path / 'run_{generation}.json', run[0])


def test_picker_states_round_trip(run: tuple[type, Population]) -> None:
    """The states of the pickers survive JSON, and they go on the same way."""
    top_frame, population = run
    operators = [op for op in byron.status.get_operators() if op.num_parents is not None]
    # the state of the run: every operator tried, after three generations
    original = OperatorPicker(operators)
    original.from_json(json.loads(json.dumps(population.ea_state['operator_picker'])))
    copy = OperatorPicker(operators)
    copy.from_json(json.loads(json.dumps(original.to_json())))
    assert copy.to_json() == original.to_json()
    # the picks are random: both start from the same state of the generator
    state = byron.rrandom.state
    picks = [original.pick() for _ in range(5)]
    byron.rrandom.state = state
    assert picks == [copy.pick() for _ in range(5)]

    parameters = ParameterPicker(mu=3, strength=0.5)
    restored = ParameterPicker()
    restored.from_json(json.loads(json.dumps(parameters.to_json())))
    assert (restored.mu, restored.lambda_, restored.strength, restored.tournament_size) == (3, 20, 0.5, 2)


@pytest.mark.parametrize('name', ['simple_ea'])
def test_checkpoint_holds_the_pickers(name: str, tmp_path: Path) -> None:
    byron.rrandom.seed(42)
    path = tmp_path / 'checkpoint.json'
    run_ea(name, make_plain_grammar(), 2, checkpoint_file=path)
    state = json.loads(path.read_text(encoding='utf-8'))['ea_state']
    # two generations of 4 calls that work, plus the aborted ones, which are
    # redrawn, all resolved at the end of the last
    calls = sum(op.stats.calls for op in byron.status.get_operators() if op.num_parents is not None)
    assert state['operator_picker']['t'] == calls >= 2 * 4
    assert all(arm['pending'] == 0 for arm in state['operator_picker']['arms'].values())
    assert set(state['operator_picker']['arms']) <= {operator_key(op) for op in byron.status.get_operators()}
    parameters = state['parameter_picker']
    # the strength starts at 0.5, and moves by 1% at each generation
    assert 0.5 / 1.01**2 <= parameters.pop('strength') <= 0.5 * 1.01**2
    assert parameters == {'mu': 6, 'lambda_': 4, 'tournament_size': 2, 'max_generation': 2}


def test_resume_replaces_the_parameters(tmp_path: Path) -> None:
    """The parameters given to a resumed run replace the saved ones."""
    top_frame = make_plain_grammar()
    reset_operator_statistics()
    byron.rrandom.seed(42)
    path = tmp_path / 'checkpoint.json'
    run_ea('simple_ea', top_frame, 2, checkpoint_file=path)
    population = byron.ea.simple_ea(
        top_frame,
        byron.evaluator.PythonEvaluator(ones, strip_phenotypes=True),
        parameters={'mu': 3, 'max_generation': 3},
        checkpoint_file=path,
        resume=True,
    )
    assert len(population) == 3
    parameters = json.loads(path.read_text(encoding='utf-8'))['ea_state']['parameter_picker']
    # the strength starts at 0.5, and moves by 1% at each generation
    assert 0.5 / 1.01**3 <= parameters.pop('strength') <= 0.5 * 1.01**3
    assert parameters == {'mu': 3, 'lambda_': 4, 'tournament_size': 2, 'max_generation': 3}


def test_resume_from_an_estimator_checkpoint(tmp_path: Path) -> None:
    """A checkpoint of the old `Estimator` resumes with fresh pickers."""
    top_frame = make_plain_grammar()
    reset_operator_statistics()
    byron.rrandom.seed(42)
    path = tmp_path / 'checkpoint.json'
    run_ea('simple_ea', top_frame, 2, checkpoint_file=path)
    data = json.loads(path.read_text(encoding='utf-8'))
    data['ea_state'] = {'estimator': {'time': 2}}
    path.write_text(json.dumps(data), encoding='utf-8')
    population = run_ea('simple_ea', top_frame, 3, checkpoint_file=path, resume=True)
    assert population.generation == 3
    assert set(json.loads(path.read_text(encoding='utf-8'))['ea_state']) == {
        'operator_picker',
        'operator_picker_init',
        'parameter_picker',
        'evaluator_stats',
        'run',
    }


def test_name_symbols(run: tuple[type, Population], tmp_path: Path) -> None:
    """The name is a `str.format` template of the symbols."""
    top_frame, population = run
    save_checkpoint(population, tmp_path / 'run_{date}_{generation:03d}_{size}_{now:%Y}.json')
    [saved] = tmp_path.iterdir()
    assert re.fullmatch(
        rf'run_\d{{4}}-\d\d-\d\d_{population.generation:03d}_{len(population)}_\d{{4}}\.json', saved.name
    )
    assert load_checkpoint(tmp_path / 'run_{date}_{generation:03d}_{size}_{now:%Y}.json', top_frame).generation == (
        population.generation
    )


@pytest.mark.parametrize(
    ('name', 'problem'), [('ckpt_{gen}.json', 'Unknown symbol {gen}'), ('ckpt_{.json', 'Malformed name')]
)
def test_bad_name(name: str, problem: str, run: tuple[type, Population], tmp_path: Path) -> None:
    with pytest.raises(ByronError, match=re.escape(problem)):
        byron.ea.Checkpointer(tmp_path / name, 'Test')
    with pytest.raises(ByronError, match=re.escape(problem)):
        save_checkpoint(run[1], tmp_path / name)
    assert list(tmp_path.iterdir()) == []


def test_latest_matches_all_symbols(tmp_path: Path) -> None:
    """The highest generation wins, as a number; other names do not match."""
    for name in ['run_1_9.json', 'run_2_10.json', 'run_3_x.json', 'other_4_99.json']:
        (tmp_path / name).write_text('{}', encoding='utf-8')
    checkpointer = byron.ea.Checkpointer(tmp_path / 'run_{pid}_{generation}.json', 'Test')
    assert checkpointer.latest == tmp_path / 'run_2_10.json'


def test_literal_braces(run: tuple[type, Population], tmp_path: Path) -> None:
    save_checkpoint(run[1], tmp_path / 'ckpt_{{x}}.json')
    assert [f.name for f in tmp_path.iterdir()] == ['ckpt_{x}.json']
    assert byron.ea.Checkpointer(tmp_path / 'ckpt_{{x}}.json', 'Test').latest == tmp_path / 'ckpt_{x}.json'


def test_resume_with_symbols(tmp_path: Path) -> None:
    """A run keeps only its latest checkpoint, and resumes from it."""
    template = tmp_path / 'ckpt_{datetime}_{generation:03d}.json'
    byron.rrandom.seed(42)
    run_ea('simple_ea', make_plain_grammar(), 3, checkpoint_file=template)
    [saved] = tmp_path.iterdir()
    assert saved.name.endswith('_003.json')
    resumed = run_ea('simple_ea', make_plain_grammar(), 5, checkpoint_file=template, resume=True)
    assert resumed.generation == 5
    assert [f.name[-9:] for f in tmp_path.iterdir()] == ['_005.json']


def test_operators_with_the_same_name_keep_their_own_state(run: tuple[type, Population]) -> None:
    """Regression test for M8: the saved states were keyed by `__name__`."""
    top_frame, population = run
    builtin = next(op for op in byron.status.get_operators() if op.num_parents == 1)

    def namesake(parent: Individual, strength: float = 1.0) -> list[Individual]:
        """An operator of the user, named like a built-in one."""
        return [parent.clone]

    namesake.__name__ = namesake.__qualname__ = builtin.__name__
    custom = byron.genetic_operator(num_parents=1)(namesake)
    before = builtin.stats.to_json()
    try:
        builtin.stats.calls, custom.stats.calls = 12, 34
        state = json.loads(json.dumps(byron.status.state_to_json()))
        builtin.stats.calls = custom.stats.calls = 0
        byron.status.state_from_json(state)
        assert (builtin.stats.calls, custom.stats.calls) == (12, 34)
        # a state saved before the fix, keyed by plain names, still loads
        byron.status.state_from_json({'operators': {'random_individual': {}, builtin.__name__: {'calls': 56}}})
        assert custom.stats.calls == 56
    finally:
        builtin.stats.from_json(before)

    # the lineage of an individual tells them apart too
    data = json.loads(json.dumps(population.individuals[0].to_json()))
    for op in (builtin, custom):
        data['lineage']['operator'] = operator_key(op)
        copy = Individual(top_frame)
        copy.from_json(data)
        assert copy.lineage.operator is op
        assert copy.to_json()['lineage']['operator'] == operator_key(op)
