# This file is part of Byron v0.8 <https://pypi.org/project/byron/>
# Copyright (c) 2023-26 Giovanni Squillero and Alberto Tonda
# SPDX-License-Identifier: Apache-2.0

"""Tests for the command line (`byron.cli`)."""

import csv
import json
import os
import subprocess
import sys
from pathlib import Path

import pytest

typer_testing = pytest.importorskip('typer.testing')

import byron  # noqa: E402
from byron.cli import app  # noqa: E402
from byron.global_symbols import DEFAULT_OPTIONS  # noqa: E402

runner = typer_testing.CliRunner()


@byron.fitness_function
def ones(text: str) -> float:
    """The number of ones."""
    return float(text.count('1'))


@pytest.fixture
def run_dir(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> Path:
    """A directory with the checkpoint of a short run, as the current one."""
    monkeypatch.chdir(tmp_path)
    monkeypatch.setitem(DEFAULT_OPTIONS, '$checkpoint_file', 'checkpoint_{generation}.json')
    bits = byron.g.macro('bits {b}', b=byron.g.array_parameter('01', 8))
    top_frame = byron.g.sequence([byron.g.bunch([bits], size=(1, 4))])
    byron.rrandom.seed(42)
    evaluator = byron.evaluator.PythonEvaluator(ones, strip_phenotypes=True)
    byron.ea.simple_ea(top_frame, evaluator, parameters={'mu': 6, 'lambda_': 4, 'max_generation': 3}, max_fitness=999.0)
    (tmp_path / 'notes.json').write_text('{"not": "a checkpoint"}', encoding='utf-8')
    return tmp_path


def test_no_arguments_lists_the_checkpoints(run_dir: Path) -> None:
    result = runner.invoke(app, [])
    assert result.exit_code == 0
    assert 'checkpoint_3.json' in result.output
    assert 'notes.json' not in result.output


def test_list_recursive(run_dir: Path) -> None:
    (run_dir / 'sub').mkdir()
    (run_dir / 'checkpoint_3.json').rename(run_dir / 'sub' / 'checkpoint_3.json')
    assert 'checkpoint_3.json' not in runner.invoke(app, ['list']).output
    assert 'checkpoint_3.json' in runner.invoke(app, ['list', '-r']).output


def test_show_defaults_to_the_latest_checkpoint(run_dir: Path) -> None:
    """The most recently modified file wins, whatever its name or generation."""
    text = (run_dir / 'checkpoint_3.json').read_text(encoding='utf-8')
    for name in ('older.json', 'newer.json'):
        (run_dir / name).write_text(text, encoding='utf-8')
    for names in (('older.json', 'checkpoint_3.json', 'newer.json'), ('newer.json', 'checkpoint_3.json', 'older.json')):
        for tick, name in enumerate(names, start=1):
            os.utime(run_dir / name, (tick, tick))
        result = runner.invoke(app, ['show', '-n', '2'])
        assert result.exit_code == 0
        assert 'generation 3' in result.output
        assert names[-1] in result.output


def test_show_breaks_a_tie_with_the_generation(run_dir: Path) -> None:
    """Files modified at the same time: the highest generation wins."""
    data = json.loads((run_dir / 'checkpoint_3.json').read_text(encoding='utf-8'))
    data['generation'] = 1
    (run_dir / 'zzz.json').write_text(json.dumps(data), encoding='utf-8')
    for name in ('zzz.json', 'checkpoint_3.json'):
        os.utime(run_dir / name, ns=(10**9, 10**9))
    result = runner.invoke(app, ['show', '-n', '1'])
    assert result.exit_code == 0
    assert 'checkpoint_3.json' in result.output


def test_show_without_checkpoints_fails(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.chdir(tmp_path)
    (tmp_path / 'notes.json').write_text('{"not": "a checkpoint"}', encoding='utf-8')
    assert runner.invoke(app, ['show']).exit_code == 1


def test_export_best(run_dir: Path) -> None:
    out = run_dir / 'out'
    result = runner.invoke(
        app, ['export', '-c', 'checkpoint_{generation}.json', '-o', str(out), '--best', '3', '-t', 's']
    )
    assert result.exit_code == 0
    rows = list(csv.DictReader((out / 'index.csv').open(encoding='utf-8')))
    assert [r['rank'] for r in rows] == ['1', '2', '3']
    texts = [(out / r['file']).read_text(encoding='utf-8') for r in rows]
    assert all(r['file'].endswith('.s') for r in rows)
    counts = [t.split('\n', 1)[1].count('1') for t in texts]  # the header holds a date
    assert counts == sorted(counts, reverse=True)


def test_export_by_id_and_refuses_to_overwrite(run_dir: Path) -> None:
    out = run_dir / 'out'
    runner.invoke(app, ['export', '-c', 'checkpoint_3.json', '-o', str(out), '--best', '1'])
    wanted = next(csv.DictReader((out / 'index.csv').open(encoding='utf-8')))['id']
    args = ['export', '-c', 'checkpoint_3.json', '-o', str(out), '--id', wanted, '--name', 'ind_{id}.txt']
    assert runner.invoke(app, args).exit_code == 0
    assert (out / f'ind_{wanted}.txt').exists()
    assert runner.invoke(app, args).exit_code == 1  # the file exists
    assert runner.invoke(app, [*args, '--force']).exit_code == 0
    assert runner.invoke(app, ['export', '-c', 'checkpoint_3.json', '-o', str(out), '--id', '999999']).exit_code == 1


def test_export_refuses_a_checkpoint_without_phenotypes(run_dir: Path) -> None:
    """A file of an older Byron, which could leave the phenotypes out."""
    data = json.loads((run_dir / 'checkpoint_3.json').read_text(encoding='utf-8'))
    for individual in data['individuals']:
        del individual['phenotype']
    (run_dir / 'bare.json').write_text(json.dumps(data), encoding='utf-8')
    result = runner.invoke(app, ['export', '-c', 'bare.json', '-o', str(run_dir / 'out')])
    assert result.exit_code == 1
    assert not (run_dir / 'out').exists()


@pytest.mark.parametrize(
    'args',
    [
        ['show', '-c', 'missing.json'],
        ['show', '-c', 'notes.json'],
        ['show', '-c', 'missing_{generation}.json'],
        ['list', 'missing_dir'],
        ['export', '-c', 'checkpoint_3.json', '-o', 'out', '--best', '1', '--id', '1'],
        ['export', '-c', 'checkpoint_3.json', '-o', 'out', '--name', '{nope}'],
    ],
)
def test_errors_exit_with_status_1(run_dir: Path, args: list[str]) -> None:
    assert runner.invoke(app, args).exit_code == 1


def test_export_under_a_non_utf8_locale(run_dir: Path) -> None:
    """The exported files are UTF-8 even if the locale is not."""
    env = os.environ | {'LC_ALL': 'C', 'LANG': 'C', 'PYTHONUTF8': '0', 'PYTHONCOERCECLOCALE': '0'}
    command = [sys.executable, '-c', 'from byron.cli import app; app()', 'export', '-o', 'out']
    result = subprocess.run(command, env=env, capture_output=True, encoding='utf-8', errors='replace', check=False)
    assert result.returncode == 0, result.stderr
    assert 'Ƒ' in (run_dir / 'out' / 'index.csv').read_text(encoding='utf-8')


def test_version() -> None:
    result = runner.invoke(app, ['version'])
    assert result.exit_code == 0
    assert byron.__codename__ in result.output


@pytest.mark.parametrize(
    'command', [[], ['list'], ['show'], ['export'], ['operators'], ['picker'], ['time'], ['fitness'], ['version']]
)
def test_h_is_help(command: list[str]) -> None:
    """'-h' is an alias of '--help', for the app and every command."""
    short, long = runner.invoke(app, [*command, '-h']), runner.invoke(app, [*command, '--help'])
    assert short.exit_code == long.exit_code == 0
    assert 'Usage' in short.output and short.output == long.output


@pytest.mark.parametrize(('type_', 'suffix'), [('go', '.go'), ('.go', '.go'), ('', '')])
def test_export_type(run_dir: Path, type_: str, suffix: str) -> None:
    """'--type'/'-t' is the extension of the files, with or without the dot."""
    out = run_dir / 'out'
    result = runner.invoke(app, ['export', '-t', type_, '-c', 'checkpoint_3.json', '-o', str(out), '--best', '1'])
    assert result.exit_code == 0
    row = next(csv.DictReader((out / 'index.csv').open(encoding='utf-8')))
    assert row['file'] == f'individual_001_{row["id"]}{suffix}'
    assert (out / row['file']).exists()


def test_name_sets_the_type_to_empty(run_dir: Path, caplog: pytest.LogCaptureFixture) -> None:
    """'--name' is the whole name: '-t' adds nothing, with a warning."""
    out = run_dir / 'out'
    result = runner.invoke(
        app, ['export', '-t', 'go', '--name', 'ind_{id}', '-c', 'checkpoint_3.json', '-o', str(out), '-b', '1']
    )
    assert result.exit_code == 0
    row = next(csv.DictReader((out / 'index.csv').open(encoding='utf-8')))
    assert row['file'] == f'ind_{row["id"]}'
    assert any(r.levelname == 'WARNING' and 'ignored' in r.getMessage() for r in caplog.records)


def test_export_defaults_to_the_current_directory(run_dir: Path) -> None:
    assert runner.invoke(app, ['export', '-c', 'checkpoint_3.json', '-b', '1']).exit_code == 0
    row = next(csv.DictReader((run_dir / 'index.csv').open(encoding='utf-8')))
    assert (run_dir / row['file']).exists()


@pytest.mark.parametrize(('format_', 'kind'), [('-ff', 'forest'), ('--format=lgp', 'lgp'), ('-fl', 'lgp')])
def test_export_images(run_dir: Path, format_: str, kind: str) -> None:
    """One image per individual, named by rank, id and kind; '-t' sets the
    format of the image."""
    pytest.importorskip('matplotlib')
    out = run_dir / 'images'
    assert runner.invoke(app, ['export', format_, '-c', 'checkpoint_3.json', '-o', str(out), '-b', '2']).exit_code == 0
    names = sorted(f.name for f in out.iterdir() if f.name != 'index.csv')
    assert len(names) == 2 and all(n.startswith('individual_00') and n.endswith(f'_{kind}.png') for n in names)
    assert runner.invoke(app, ['export', format_, '-c', 'checkpoint_3.json', '-o', str(out), '-b', '1']).exit_code == 1
    result = runner.invoke(app, ['export', format_, '-c', 'checkpoint_3.json', '-o', str(out), '-b', '1', '-t', 'svg'])
    assert result.exit_code == 0
    assert any(f.suffix == '.svg' and f.read_text(encoding='utf-8').startswith('<?xml') for f in out.iterdir())


@pytest.mark.parametrize('format_', ['x', 'sf', ''])
def test_export_rejects_an_unknown_format(run_dir: Path, format_: str) -> None:
    assert runner.invoke(app, ['export', '-f', format_, '-c', 'checkpoint_3.json']).exit_code != 0


@pytest.fixture
def references(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> tuple[byron.classes.population.Population, dict]:
    """A population with references and choices, and its checkpoint."""
    monkeypatch.chdir(tmp_path)
    var = byron.g.macro('var {_node} = {v}', v=byron.g.integer_parameter(0, 10))
    use = byron.g.macro(
        '{x} {op}= {y}',
        x=byron.g.global_reference(var),
        op=byron.g.choice_parameter(['+', '-', '*']),
        y=byron.g.integer_parameter(0, 9),
    )
    top_frame = byron.g.sequence([byron.g.bunch([var], size=(1, 3)), byron.g.bunch([use], size=(1, 4))])
    byron.rrandom.seed(7)
    evaluator = byron.evaluator.PythonEvaluator(ones)
    population = byron.ea.simple_ea(
        top_frame, evaluator, parameters={'mu': 4, 'lambda_': 2, 'max_generation': 2}, checkpoint_file=None
    )
    byron.ea.save_checkpoint(population, 'saved.json')
    return population, json.loads(Path('saved.json').read_text(encoding='utf-8'))


def test_genome_matches_the_canonic_individual(references: tuple[byron.classes.population.Population, dict]) -> None:
    """The genome rebuilt from a checkpoint, without the grammar, has the
    nodes, the edges and the texts of the canonic form of the individual."""
    from byron.classes.node_reference import NodeReference
    from byron.classes.node_view import NodeView
    from byron.cli import _canonic_ids, _genome
    from byron.global_symbols import MACRO

    population, data = references
    for individual, saved in zip(population.individuals, data['individuals']):
        # the Individual must live: its __del__ clears the genome
        twin = individual.canonic_representation
        canonic = twin.G
        G, colors, texts = _genome(data, saved, _canonic_ids(saved))
        assert set(G.nodes) == set(canonic.nodes)
        for kind in ('syntax', 'link'):
            expected = sorted((u, v) for u, v, k in canonic.edges(data='_type') if k == kind)
            assert sorted((u, v) for u, v, k in G.edges(data='_type') if k == kind) == expected
        macros = [n for n in canonic if n and canonic.nodes[n]['_type'] == MACRO]
        assert {n: texts[n] for n in macros} == {n: NodeView(NodeReference(canonic, n)).safe_dump for n in macros}
        # one color per element
        assert len(set(colors.values())) == len({type(canonic.nodes[n]['_selement']) for n in canonic})


def test_genome_reads_the_forms_of_the_alternatives() -> None:
    """The current form of an alternative of parameters gives the text of the
    macro and, if it is a reference, an edge."""
    from byron.classes.node import Node
    from byron.classes.node_reference import NodeReference
    from byron.classes.node_view import NodeView
    from byron.cli import _genome
    from byron.grammar.signature import signature
    from byron.operators.initializers import generate_individual

    var = byron.g.macro('var {_node}')
    form = byron.g.global_reference(var) | [byron.g.integer_parameter(0, 100) | byron.g.choice_parameter(['a', 'b'])]
    top_frame = byron.g.sequence([byron.g.bunch([var], size=(1, 3)), byron.g.macro('use {x}', x=form)])
    data = {'grammar': signature(top_frame).description}
    byron.rrandom.seed(42)
    kinds = set()
    for _ in range(40):
        individual = generate_individual(top_frame=top_frame)
        G = individual.genome
        graph, _, texts = _genome(data, json.loads(json.dumps(individual.to_json())), {int(n): int(n) for n in G})
        assert sorted(graph.edges(data='_type')) == sorted(G.edges(data='_type'))
        assert all(text == NodeView(NodeReference(G, Node(n))).safe_dump for n, text in texts.items())
        (parameter,) = individual.parameters
        kinds |= parameter.levels[-1].form.to_json().keys()
    assert kinds == {'target', 'value', 'index'}


def test_export_normalizes_the_ids(references: tuple[byron.classes.population.Population, dict]) -> None:
    """By default, the phenotype of the canonic form; with --no-normalize, as
    saved. The first line, the header, holds the time of the dump."""
    population, data = references
    extra = population.population_extra_parameters
    for flag, out in (([], 'normal'), (['--no-normalize'], 'saved')):
        assert runner.invoke(app, ['export', '-c', 'saved.json', '-o', out, *flag]).exit_code == 0
    for row in csv.DictReader((Path('normal') / 'index.csv').open(encoding='utf-8')):
        individual = next(i for i in population.individuals if str(i.id) == row['id'])
        body = Path('normal', row['file']).read_text(encoding='utf-8').split('\n', 1)[1]
        assert body == individual.create_phenotype(extra).split('\n', 1)[1]
        body = Path('saved', row['file']).read_text(encoding='utf-8').split('\n', 1)[1]
        assert body == individual.create_phenotype(extra, real_nodes=True).split('\n', 1)[1]


def test_default_checkpoint_is_the_most_recent_and_logs_the_ignored(
    run_dir: Path, caplog: pytest.LogCaptureFixture
) -> None:
    """Without '-c', the most recently modified checkpoint of the directory."""
    byron.logging.set_level('INFO')
    caplog.set_level('INFO', logger='byron')
    (run_dir / 'checkpoint_3.json').rename(run_dir / 'old.json')
    os.utime(run_dir / 'old.json', (1, 1))
    (run_dir / 'new.json').write_text((run_dir / 'old.json').read_text(encoding='utf-8'), encoding='utf-8')
    result = runner.invoke(app, ['show', '-n', '1'])
    assert result.exit_code == 0 and 'new.json' in result.output
    assert any(r.levelname == 'INFO' and 'old.json' in r.getMessage() for r in caplog.records)


@pytest.mark.parametrize(
    ('command', 'text'),
    [('operators', 'Genetic Operators'), ('picker', 'Operator'), ('time', 'Time'), ('fitness', 'Fitness')],
)
def test_tables(run_dir: Path, command: str, text: str) -> None:
    """The tables of a finished run, from its checkpoint."""
    result = runner.invoke(app, [command])
    assert result.exit_code == 0, result.output
    assert text in result.output
