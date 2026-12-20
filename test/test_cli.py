# This file is part of Byron v0.8 <https://pypi.org/project/byron/>
# Copyright (c) 2023-26 Giovanni Squillero and Alberto Tonda
# SPDX-License-Identifier: Apache-2.0

"""Tests for the command line (`byron.cli`)."""

import csv
import json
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
    bits = byron.f.macro('bits {b}', b=byron.f.array_parameter('01', 8))
    top_frame = byron.f.sequence([byron.f.bunch([bits], size=(1, 4))])
    byron.rrandom.seed(42)
    evaluator = byron.evaluator.PythonEvaluator(ones, strip_phenotypes=True)
    byron.ea.simple_ea(top_frame, evaluator, max_generation=3, mu=6, lambda_=4, max_fitness=999.0)
    (tmp_path / 'notes.json').write_text('{"not": "a checkpoint"}')
    return tmp_path


def test_no_arguments_lists_the_checkpoints(run_dir: Path) -> None:
    result = runner.invoke(app, [], terminal_width=200)
    assert result.exit_code == 0
    assert 'checkpoint_3.json' in result.output
    assert 'notes.json' not in result.output


def test_list_recursive(run_dir: Path) -> None:
    (run_dir / 'sub').mkdir()
    (run_dir / 'checkpoint_3.json').rename(run_dir / 'sub' / 'checkpoint_3.json')
    assert 'checkpoint_3.json' not in runner.invoke(app, ['list'], terminal_width=200).output
    assert 'checkpoint_3.json' in runner.invoke(app, ['list', '-r'], terminal_width=200).output


def test_show_defaults_to_the_latest_checkpoint(run_dir: Path) -> None:
    result = runner.invoke(app, ['show', '-n', '2'], terminal_width=200)
    assert result.exit_code == 0
    assert 'generation 3' in result.output


def test_export_best(run_dir: Path) -> None:
    out = run_dir / 'out'
    result = runner.invoke(app, ['export', 'checkpoint_{generation}.json', str(out), '--best', '3', '-t', 's'])
    assert result.exit_code == 0
    rows = list(csv.DictReader((out / 'index.csv').open()))
    assert [r['rank'] for r in rows] == ['1', '2', '3']
    texts = [(out / r['file']).read_text() for r in rows]
    assert all(r['file'].endswith('.s') for r in rows)
    counts = [t.split('\n', 1)[1].count('1') for t in texts]  # the header holds a date
    assert counts == sorted(counts, reverse=True)


def test_export_by_id_and_refuses_to_overwrite(run_dir: Path) -> None:
    out = run_dir / 'out'
    runner.invoke(app, ['export', 'checkpoint_3.json', str(out), '--best', '1'])
    wanted = next(csv.DictReader((out / 'index.csv').open()))['id']
    args = ['export', 'checkpoint_3.json', str(out), '--id', wanted, '--name', 'ind_{id}.txt']
    assert runner.invoke(app, args).exit_code == 0
    assert (out / f'ind_{wanted}.txt').exists()
    assert runner.invoke(app, args).exit_code == 1  # the file exists
    assert runner.invoke(app, [*args, '--force']).exit_code == 0
    assert runner.invoke(app, ['export', 'checkpoint_3.json', str(out), '--id', '999999']).exit_code == 1


def test_export_refuses_a_checkpoint_without_phenotypes(run_dir: Path) -> None:
    """A file of an older Byron, which could leave the phenotypes out."""
    data = json.loads((run_dir / 'checkpoint_3.json').read_text())
    for individual in data['individuals']:
        del individual['phenotype']
    (run_dir / 'bare.json').write_text(json.dumps(data))
    result = runner.invoke(app, ['export', 'bare.json', str(run_dir / 'out')])
    assert result.exit_code == 1
    assert not (run_dir / 'out').exists()


@pytest.mark.parametrize(
    'args',
    [
        ['show', 'missing.json'],
        ['show', 'notes.json'],
        ['show', 'missing_{generation}.json'],
        ['list', 'missing_dir'],
        ['export', 'checkpoint_3.json', 'out', '--best', '1', '--id', '1'],
        ['export', 'checkpoint_3.json', 'out', '--name', '{nope}'],
    ],
)
def test_errors_exit_with_status_1(run_dir: Path, args: list[str]) -> None:
    assert runner.invoke(app, args).exit_code == 1


def test_version() -> None:
    result = runner.invoke(app, ['version'])
    assert result.exit_code == 0
    assert byron.__codename__ in result.output


@pytest.mark.parametrize('command', [[], ['list'], ['show'], ['export'], ['version']])
def test_h_is_help(command: list[str]) -> None:
    """'-h' is an alias of '--help', for the app and every command."""
    short, long = runner.invoke(app, [*command, '-h']), runner.invoke(app, [*command, '--help'])
    assert short.exit_code == long.exit_code == 0
    assert 'Usage' in short.output and short.output == long.output


@pytest.mark.parametrize(('type_', 'suffix'), [('go', '.go'), ('.go', '.go'), ('', '')])
def test_export_type(run_dir: Path, type_: str, suffix: str) -> None:
    """'--type'/'-t' is the extension of the files, with or without the dot."""
    out = run_dir / 'out'
    result = runner.invoke(app, ['export', '-t', type_, 'checkpoint_3.json', str(out), '--best', '1'])
    assert result.exit_code == 0
    row = next(csv.DictReader((out / 'index.csv').open()))
    assert row['file'] == f"individual_001_{row['id']}{suffix}"
    assert (out / row['file']).exists()


def test_name_sets_the_type_to_empty(run_dir: Path, caplog: pytest.LogCaptureFixture) -> None:
    """'--name' is the whole name: '-t' adds nothing, with a warning."""
    out = run_dir / 'out'
    result = runner.invoke(app, ['export', '-t', 'go', '--name', 'ind_{id}', 'checkpoint_3.json', str(out), '-b', '1'])
    assert result.exit_code == 0
    row = next(csv.DictReader((out / 'index.csv').open()))
    assert row['file'] == f"ind_{row['id']}"
    assert any(r.levelname == 'WARNING' and 'ignored' in r.getMessage() for r in caplog.records)
