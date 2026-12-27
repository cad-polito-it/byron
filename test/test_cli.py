# This file is part of Byron v0.8 <https://pypi.org/project/byron/>
# Copyright (c) 2023-26 Giovanni Squillero and Alberto Tonda
# SPDX-License-Identifier: Apache-2.0

"""Tests for the command line (`byron.cli`)."""

import gzip
import io
import json
import os
import re
import subprocess
import sys
from pathlib import Path

import pytest
from rich.console import Console

typer_testing = pytest.importorskip('typer.testing')

import byron  # noqa: E402
from byron.cli import _file_size, _reason_text, _Record, _totals, app  # noqa: E402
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


@pytest.mark.parametrize('command', ['checkpoint', 'cp'])
def test_list_defaults_to_the_latest_checkpoint(run_dir: Path, command: str) -> None:
    """The most recently modified file wins, whatever its name or generation."""
    text = (run_dir / 'checkpoint_3.json').read_text(encoding='utf-8')
    for name in ('older.json', 'newer.json'):
        (run_dir / name).write_text(text, encoding='utf-8')
    for names in (('older.json', 'checkpoint_3.json', 'newer.json'), ('newer.json', 'checkpoint_3.json', 'older.json')):
        for tick, name in enumerate(names, start=1):
            os.utime(run_dir / name, (tick, tick))
        result = runner.invoke(app, [command, '--list'])
        assert result.exit_code == 0
        assert f'{names[-1]}: saved by' in result.output


def test_files_are_in_alphabetic_order_with_the_ignored_dimmed(
    problem_dir: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """One default for each type, the most recent file."""
    for source, copy in (('checkpoint_3.json', 'A.json'), ('problems.json.gz', 'z.json.gz')):
        (problem_dir / copy).write_bytes((problem_dir / source).read_bytes())
        os.utime(problem_dir / copy, (1, 1))
    console = Console(file=io.StringIO(), force_terminal=True, width=120)
    monkeypatch.setattr(byron.logging, '_console', console)
    assert runner.invoke(app, []).exit_code == 0
    rows = [line for line in console.file.getvalue().splitlines() if '.json' in line]
    names = ['A.json', 'checkpoint_3.json', 'problems.json.gz', 'z.json.gz']
    assert len(rows) == 4 and all(name in row for name, row in zip(names, rows))
    assert ['\x1b[2m' in row for row in rows] == [True, False, False, True]


def test_title_is_the_directory(run_dir: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    """The whole path, with '~' for the home directory."""
    monkeypatch.setattr(Path, 'home', lambda: Path.cwd().parent)
    assert f'Byron files in ~/{run_dir.name}' in ' '.join(runner.invoke(app, []).output.split())


def test_list_breaks_a_tie_with_the_generation(run_dir: Path) -> None:
    """Files modified at the same time: the highest generation wins."""
    data = json.loads((run_dir / 'checkpoint_3.json').read_text(encoding='utf-8'))
    data['generation'] = 1
    (run_dir / 'zzz.json').write_text(json.dumps(data), encoding='utf-8')
    for name in ('zzz.json', 'checkpoint_3.json'):
        os.utime(run_dir / name, ns=(10**9, 10**9))
    result = runner.invoke(app, ['cp', '-l'])
    assert result.exit_code == 0
    assert 'checkpoint_3.json' in result.output


def test_list_without_checkpoints_fails(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.chdir(tmp_path)
    (tmp_path / 'notes.json').write_text('{"not": "a checkpoint"}', encoding='utf-8')
    assert runner.invoke(app, ['cp', '--list']).exit_code == 1


def test_export_all_and_by_number(run_dir: Path) -> None:
    """The ids and the numbers of the list, best first."""
    individuals = json.loads((run_dir / 'checkpoint_3.json').read_text(encoding='utf-8'))['individuals']
    assert runner.invoke(app, ['cp', '-ea', '-O', 'all/of/them']).exit_code == 0
    files = {f.name for f in (run_dir / 'all' / 'of' / 'them').iterdir()}
    assert files == {f'individual-{i["id"]}.txt' for i in individuals}
    counts = list()
    for n in range(1, len(individuals) + 1):
        assert runner.invoke(app, ['cp', '-e', f'n{n}', '-o', 'one.txt', '--force']).exit_code == 0
        counts.append((run_dir / 'one.txt').read_text(encoding='utf-8').split('\n', 1)[1].count('1'))
    assert counts == sorted(counts, reverse=True)
    wanted = individuals[-1]['id']
    for number, name in ((f'{wanted}', '.py'), (f'i{wanted}', 'x-%d.go'), (f'I{wanted}', './%06d')):
        assert runner.invoke(app, ['cp', '--export', number, '-o', name]).exit_code == 0
    for name in (f'individual-{wanted}.py', f'x-{wanted}.go', f'{wanted:06d}'):
        assert (run_dir / name).is_file()


def test_export_refuses_to_overwrite(run_dir: Path) -> None:
    args = ['cp', '-e', 'n1', '-o', 'out.txt']
    (run_dir / 'out.txt').write_text('mine', encoding='utf-8')
    assert runner.invoke(app, args).exit_code == 1
    assert (run_dir / 'out.txt').read_text(encoding='utf-8') == 'mine'
    assert runner.invoke(app, [*args, '--force']).exit_code == 0
    assert (run_dir / 'out.txt').read_text(encoding='utf-8') != 'mine'


def test_export_uses_the_extension_of_the_evaluator(run_dir: Path) -> None:
    data = json.loads((run_dir / 'checkpoint_3.json').read_text(encoding='utf-8'))
    assert data['ea_state']['evaluator_stats']['extension'] == ''  # a PythonEvaluator
    data['ea_state']['evaluator_stats']['extension'] = '.go'
    (run_dir / 'go.json').write_text(json.dumps(data), encoding='utf-8')
    del data['ea_state']  # an older file
    (run_dir / 'old.json').write_text(json.dumps(data), encoding='utf-8')
    for name in ('go', 'old'):
        assert runner.invoke(app, ['cp', '-e', 'n1', '-f', f'{name}.json', '-O', name]).exit_code == 0
    assert [f.suffix for f in (*Path('go').iterdir(), *Path('old').iterdir())] == ['.go', '.txt']


def test_export_refuses_a_checkpoint_without_phenotypes(run_dir: Path) -> None:
    """A file of an older Byron, which could leave the phenotypes out."""
    data = json.loads((run_dir / 'checkpoint_3.json').read_text(encoding='utf-8'))
    for individual in data['individuals']:
        del individual['phenotype']
    (run_dir / 'bare.json').write_text(json.dumps(data), encoding='utf-8')
    result = runner.invoke(app, ['cp', '-ea', '-f', 'bare.json', '-O', 'out'])
    assert result.exit_code == 1
    assert not (run_dir / 'out').exists()


@pytest.mark.parametrize(
    'args',
    [
        ['--list', '-f', 'missing.json'],
        ['--list', '-f', 'notes.json'],
        ['--export', '999999'],
        ['--export', 'n0'],
        ['--export', 'n999'],
        ['--export', 'x1'],
        ['--export-all', '-o', 'same.txt'],
    ],
)
def test_errors_exit_with_status_1(run_dir: Path, args: list[str]) -> None:
    before = set(run_dir.iterdir())
    assert runner.invoke(app, ['checkpoint', *args]).exit_code == 1
    assert set(run_dir.iterdir()) == before


def test_export_under_a_non_utf8_locale(run_dir: Path) -> None:
    """The exported files are UTF-8 even if the locale is not."""
    data = json.loads((run_dir / 'checkpoint_3.json').read_text(encoding='utf-8'))
    for individual in data['individuals']:
        individual['phenotype'] += 'Ƒ'
    (run_dir / 'utf8.json').write_text(json.dumps(data), encoding='utf-8')
    env = os.environ | {'LC_ALL': 'C', 'LANG': 'C', 'PYTHONUTF8': '0', 'PYTHONCOERCECLOCALE': '0'}
    args = ['cp', '-e', 'n1', '-f', 'utf8.json', '-o', 'out.txt']
    command = [sys.executable, '-c', 'from byron.cli import app; app()', *args]
    result = subprocess.run(command, env=env, capture_output=True, encoding='utf-8', errors='replace', check=False)
    assert result.returncode == 0, result.stderr
    assert 'Ƒ' in (run_dir / 'out.txt').read_text(encoding='utf-8')


@pytest.mark.parametrize(
    ('args', 'text'),
    [
        (['--list', '--export', '1'], "'--export'"),
        (['--list', '--force'], "'--force'"),
        (['-f', 'checkpoint_3.json'], "'--file'"),
    ],
)
def test_wrong_actions(run_dir: Path, args: list[str], text: str, caplog: pytest.LogCaptureFixture) -> None:
    """One action at a time, only with its own options."""
    assert runner.invoke(app, ['checkpoint', *args]).exit_code == 1
    assert any(r.levelname == 'ERROR' and text in r.getMessage() for r in caplog.records)


def test_commands_list_their_files_by_default(problem_dir: Path) -> None:
    for commands, own, other in (
        (('checkpoint', 'cp'), 'checkpoint_3.json', 'problems.json.gz'),
        (('problems', 'p'), 'problems.json.gz', 'checkpoint_3.json'),
    ):
        first, second = (runner.invoke(app, [c]) for c in commands)
        assert first.exit_code == 0 and first.output == second.output
        assert own in first.output and other not in first.output


@pytest.mark.parametrize('command', ['checkpoints', 'list', 'show', 'export', 'operators', 'picker', 'time', 'fitness'])
def test_old_commands_are_gone(command: str) -> None:
    assert runner.invoke(app, [command]).exit_code == 2


def test_version() -> None:
    result = runner.invoke(app, ['version'])
    assert result.exit_code == 0
    assert byron.__codename__ in result.output


@pytest.mark.parametrize('command', [[], ['checkpoint'], ['cp'], ['p', '--list'], ['version']])
def test_h_is_help(command: list[str]) -> None:
    """'-h' is an alias of '--help', for the app and every command."""
    short, long = runner.invoke(app, [*command, '-h']), runner.invoke(app, [*command, '--help'])
    assert short.exit_code == long.exit_code == 0
    assert 'Usage' in short.output and short.output == long.output


@pytest.mark.parametrize('command', ['cp', 'p'])
@pytest.mark.parametrize(('option', 'kind'), [('-el', 'lgp'), ('-ef', 'forest'), ('--export-lgp', 'lgp')])
def test_export_images(problem_dir: Path, command: str, option: str, kind: str) -> None:
    pytest.importorskip('matplotlib')
    out = problem_dir / 'images'
    args = [command, option, 'n1', '-O', 'images']
    assert runner.invoke(app, args).exit_code == 0
    (image,) = out.iterdir()
    assert image.name.startswith('individual-') and image.name.endswith(f'-{kind}.png')
    assert runner.invoke(app, args).exit_code == 1  # it exists
    assert runner.invoke(app, [*args, '-o', '.svg']).exit_code == 0
    assert image.with_suffix('.svg').read_text(encoding='utf-8').startswith('<?xml')
    assert runner.invoke(app, [*args, '-o', '.nope']).exit_code == 1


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
        canonic = individual.canonic_representation.G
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
    """The phenotype of the canonic form. The first line, the header, holds
    the time of the dump."""
    population, _ = references
    extra = population.population_extra_parameters
    assert runner.invoke(app, ['cp', '-ea', '-f', 'saved.json', '-O', 'out']).exit_code == 0
    for individual in population.individuals:
        body = Path('out', f'individual-{individual.id}.txt').read_text(encoding='utf-8').split('\n', 1)[1]
        assert body == individual.create_phenotype(extra).split('\n', 1)[1]


@byron.fitness_function
def always_fails(text: str) -> float:
    """Raises an exception that names a node of the program."""
    raise ValueError(f"bad node {re.search(r'n[0-9]+', text)[0]}")


def test_problems_are_already_normalized(references: tuple[byron.classes.population.Population, dict]) -> None:
    """A problem is exported as it was evaluated, and matches its messages."""
    population, _ = references
    single = byron.classes.population.Population(population.top_frame)
    single += [population.individuals[0].clone]
    individual = single.individuals[0]
    byron.evaluator.PythonEvaluator(always_fails, default_result=0.0, problems=True)(single)
    assert runner.invoke(app, ['p', '-ea', '-rt']).exit_code == 0
    text = Path(f'individual-{individual.id}.txt').read_text(encoding='utf-8')
    extra = single.population_extra_parameters
    assert text.split('\n', 1)[1] == individual.create_phenotype(extra).split('\n', 1)[1]
    node = re.search(r'\bn[0-9]+\b', text)[0]
    assert f'bad node {node}\n' in Path(f'individual-{individual.id}-reason.txt').read_text(encoding='utf-8')


def test_default_checkpoint_is_the_most_recent_and_logs_the_ignored(
    run_dir: Path, caplog: pytest.LogCaptureFixture
) -> None:
    """Without '-f', the most recently modified checkpoint of the directory."""
    byron.logging.set_level('DEBUG')
    caplog.set_level('DEBUG', logger='byron')
    (run_dir / 'checkpoint_3.json').rename(run_dir / 'old.json')
    os.utime(run_dir / 'old.json', (1, 1))
    (run_dir / 'new.json').write_text((run_dir / 'old.json').read_text(encoding='utf-8'), encoding='utf-8')
    result = runner.invoke(app, ['cp', '-l'])
    assert result.exit_code == 0 and 'new.json' in result.output
    assert any(r.levelname == 'DEBUG' and 'old.json' in r.getMessage() for r in caplog.records)


@pytest.mark.parametrize(
    ('command', 'text'),
    [('operators', 'Genetic Operators'), ('picker', 'Operator'), ('time', 'Time'), ('fitness', 'Fitness')],
)
def test_tables(run_dir: Path, command: str, text: str) -> None:
    """The tables of a finished run, from its checkpoint."""
    result = runner.invoke(app, ['cp', f'--{command}'])
    assert result.exit_code == 0, result.output
    assert text in result.output


# byron problems


@byron.fitness_function
def fragile(text: str) -> float:
    """Raises an exception for some programs."""
    if text.count('1') % 3 == 0:
        raise ValueError("a multiple of [bold]three[/]")
    return float(text.count('1'))


@pytest.fixture
def problem_dir(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> Path:
    """A directory with the problems and the checkpoint of a short run."""
    monkeypatch.chdir(tmp_path)
    monkeypatch.setitem(DEFAULT_OPTIONS, '$checkpoint_file', 'checkpoint_{generation}.json')
    bits = byron.g.macro('bits {b}', b=byron.g.array_parameter('01', 8))
    top_frame = byron.g.sequence([byron.g.bunch([bits], size=(1, 4))])
    byron.rrandom.seed(42)
    log = byron.evaluator.ProblemLog(slowest=3)
    evaluator = byron.evaluator.PythonEvaluator(fragile, strip_phenotypes=True, default_result=0, problems=log)
    byron.ea.simple_ea(top_frame, evaluator, parameters={'mu': 9, 'lambda_': 6, 'max_generation': 3}, max_fitness=99.0)
    assert log.entries
    return tmp_path


def test_the_lists_of_individuals_are_alike(problem_dir: Path) -> None:
    """The same columns, and every individual once."""
    headers = list()
    for command, file in (('cp', 'checkpoint_3.json'), ('p', 'problems.json.gz')):
        result = runner.invoke(app, [command, '-l'], env={'COLUMNS': '200'})
        assert result.exit_code == 0 and file in result.output
        rows = [[c.strip() for c in r.split('│')[1:-1]] for r in result.output.splitlines() if r.startswith('│')]
        rows = [r for r in rows if r[0]]  # not the second line of a row
        headers.append(next(r.split() for r in result.output.splitlines() if r.startswith('┃')))
        assert [r[0] for r in rows] == [str(n + 1) for n in range(len(rows))]
        assert len({r[1] for r in rows}) == len(rows)
        problems = [r[-1] for r in rows]
        assert all(p == 'n.a.' for p in problems) if command == 'cp' else 'n.a.' not in problems
    assert headers[0] == headers[1]
    # the slowest individuals have a fitness, unless they failed
    assert any(r[2] != 'n.a.' and r[-1].startswith('slow') for r in rows) or all(r[2] == 'n.a.' for r in rows)
    assert '[bold]three[/]' in result.output  # the reason is shown as it is
    result = runner.invoke(app, ['p', '--slowest', '-f', 'problems.json.gz'])
    assert result.exit_code == 0 and 'outliers' in result.output


def test_no_arguments_lists_every_file(problem_dir: Path) -> None:
    (problem_dir / 'notes.json').write_text('{"not": "a file of Byron"}', encoding='utf-8')
    result = runner.invoke(app, [], env={'COLUMNS': '120'})
    assert result.exit_code == 0
    assert 'notes.json' not in result.output
    checkpoint = json.loads((problem_dir / 'checkpoint_3.json').read_text(encoding='utf-8'))
    with gzip.open(problem_dir / 'problems.json.gz', 'rt', encoding='utf-8') as file:
        problems = json.load(file)
    saved = {i['id'] for entry in problems['problems'] for i in entry['individuals']}
    saved |= {slow['individual']['id'] for slow in problems['slowest']}
    for name, type_, individuals in (
        ('checkpoint_3.json', 'checkpoint', len(checkpoint['individuals'])),
        ('problems.json.gz', 'problems', len(saved)),
    ):
        row = next(line for line in result.output.splitlines() if name in line)
        cells = [cell.strip() for cell in row.split('│')[1:-1]]
        assert cells[0] == name and cells[3:] == [type_, str(individuals)]
        assert cells[1].endswith(('B', 'KiB'))


@pytest.mark.parametrize(
    'content',
    [
        gzip.compress(b'{\n "format": "byron-problems/1", ' + b' ' * 10_000)[:-20],  # truncated
        gzip.compress(b'{"format": "byron-problems/1"}')[:10] + b'\xff' * 20,  # corrupt
        gzip.compress(b'{"format": "byron-problems/1", oops'),  # not JSON
    ],
)
def test_no_arguments_skips_broken_files(tmp_path: Path, monkeypatch: pytest.MonkeyPatch, content: bytes) -> None:
    monkeypatch.chdir(tmp_path)
    (tmp_path / 'broken.json.gz').write_bytes(content)
    result = runner.invoke(app, [])
    assert result.exit_code == 0
    assert 'broken.json.gz' not in result.output


@pytest.mark.parametrize(
    'size, text',
    [(0, '0 B'), (1023, '1023 B'), (1024, '1 KiB'), (1024**2 - 1, '1 MiB'), (5 * 1024**3, '5 GiB')],
)
def test_file_size(size: int, text: str) -> None:
    assert _file_size(size) == text


def test_the_list_fits_a_narrow_terminal(problem_dir: Path) -> None:
    result = runner.invoke(app, ['p', '-l'], env={'COLUMNS': '80'})
    assert 'Problem' in result.output and 'Lines' in result.output and 'exception' in result.output


def test_problems_reason(problem_dir: Path) -> None:
    """All the ways to tell what went wrong."""
    with gzip.open(problem_dir / 'problems.json.gz', 'rt', encoding='utf-8') as file:
        entry = json.load(file)['problems'][0]
    number, message = entry['individuals'][0]['id'], 'a multiple of [bold]three[/]'
    outputs, files = dict(), dict()
    for how in ('', 't', 'json', 'e', 'none'):
        args = ['p', '-e', str(number), '-O', how or 'screen', *([f'-r{how}'] if how else [])]
        result = runner.invoke(app, args)
        assert result.exit_code == 0, result.output
        outputs[how] = result.output
        files[how] = {f.name: f.read_text(encoding='utf-8') for f in (problem_dir / (how or 'screen')).iterdir()}
    name = f'individual-{number}.txt'
    assert [how for how, text in outputs.items() if message in text] == ['']
    with pytest.raises(ValueError, match='three'):
        fragile(files[''][name])
    assert files[''] == files['none'] == {name: files[''][name]}
    assert message in files['t'][f'individual-{number}-reason.txt'] and files['t'][name] == files[''][name]
    (problem,) = [p for p in json.loads(files['json'][f'individual-{number}-reason.json'])['problems'] if 'count' in p]
    assert message in problem['reason'] and 'fragile' in problem['traceback']
    comments, program = files['e'][name][: -len(files[''][name])], files['e'][name][-len(files[''][name]) :]
    assert program == files[''][name] and message in comments
    assert all(line.startswith(';') for line in comments.splitlines())
    assert runner.invoke(app, ['p', '-e', str(number), '-rx']).exit_code == 2


def test_problems_totals() -> None:
    """A repeated problem is saved once, one beyond the limit is not."""
    entries = [{'kind': 'crash', 'count': 1}, {'kind': 'timeout', 'count': 3}]
    data = {'counts': {'timeout': 3, 'crash': 9}, 'problems': entries}
    assert _totals(data) == ['crash: 9 (only 1 saved)', 'timeout: 3']
    assert _totals({'individuals': []}) == []
    texts = [_reason_text(_Record(individual={'id': 4}, fitness=None, problems=[e | {'reason': ''}])) for e in entries]
    assert ['Occurrences: 3' in t.plain for t in texts] == [False, True]
    assert 'Occurrences' not in texts[0].plain


def test_problems_reason_is_styled_on_the_screen_only(problem_dir: Path) -> None:
    record = _Record(
        individual={'id': 4}, fitness=None, problems=[{'kind': 'crash', 'reason': 'boom', 'stderr': '[b]\n'}]
    )
    text = _reason_text(record)
    assert text.plain == 'Individual i4\nProblem: crash\nReason: boom\n--- stderr ---\n[b]\n---\n'
    assert [text.plain[s.start : s.end] for s in text.spans if 'red' in str(s.style)] == ['crash\n']
    assert runner.invoke(app, ['p', '-ea', '-rt']).exit_code == 0
    assert all('\x1b' not in f.read_text(encoding='utf-8') for f in problem_dir.glob('*-reason.txt'))


def test_problems_comment_of_older_files(problem_dir: Path) -> None:
    """Without the comment symbol, it is taken from the header, if any."""
    with gzip.open(problem_dir / 'problems.json.gz', 'rt', encoding='utf-8') as file:
        data = json.load(file)
    del data['comment']
    individual = data['problems'][0]['individuals'][0]
    args = ['p', '-e', str(individual['id']), '-re', '-o', 'x.go', '-f', 'old.json']
    for header, code in (('', 1), ('// Automagically written by Byron v0.8 on 1-Jan-2026 at 00:00:00\n', 0)):
        individual['phenotype'] = header + individual['phenotype']
        (problem_dir / 'old.json').write_text(json.dumps(data), encoding='utf-8')
        assert runner.invoke(app, args).exit_code == code
        assert (problem_dir / 'x.go').exists() == (code == 0)
    assert (problem_dir / 'x.go').read_text(encoding='utf-8').startswith('// Individual')


@pytest.mark.parametrize(
    'args',
    [
        ['--list', '-f', 'missing.json'],
        ['--list', '-f', 'checkpoint_3.json'],
        ['--slowest', '-rt'],
        ['--export-lgp', 'n1', '-rt'],
        ['--list', '--slowest'],
    ],
)
def test_problems_errors(problem_dir: Path, args: list[str]) -> None:
    assert runner.invoke(app, ['problems', *args]).exit_code == 1


def test_problems_without_files_fail(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.chdir(tmp_path)
    assert runner.invoke(app, ['problems', '--list']).exit_code == 1
    assert runner.invoke(app, ['problems']).exit_code == 0
