###################################|###|####################################
#   _____                          |   |                                   #
#  |  __ \--.--.----.-----.-----.  |===|  This file is part of Byron, an   #
#  |  __ <  |  |   _|  _  |     |  |___|  evolutionary source-code fuzzer. #
#  |____/ ___  |__| |_____|__|__|   ).(   Version 0.8a2 "Don Juan"         #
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
# v1 / December 2026 / Claude Code (CC)

"""The command line of Byron: inspecting checkpoints and saving individuals.

Installed as the command ``byron`` (it needs the extra ``cli``, i.e., Typer).
Without arguments, it lists the checkpoints in the current directory; see
``byron --help`` for the other commands. A checkpoint is the whole state of
a run (the grammar, the population, the parameters, the state of the run);
the command line reads only the population part, with the phenotype of each
individual, so it needs no grammar.
"""

__all__ = ['app', 'main']

import csv
from datetime import datetime
from functools import cmp_to_key
from pathlib import Path
from typing import Annotated

try:
    import typer
except ImportError as problem:  # the extra 'cli' is missing
    raise SystemExit("byron: Typer is not installed: expected the extra 'cli' — pip install 'byron[cli]'") from problem
from rich.table import Table

import byron
from byron import logging as byron_logging
from byron.classes.fitness import FitnessABC
from byron.classes.jsonable import Jsonable
from byron.classes.population import POPULATION_FORMAT
from byron.ea.checkpoint import Checkpointer, _fields
from byron.fitness import fitness_from_json

app = typer.Typer(
    help="Byron, an evolutionary source-code fuzzer: inspect checkpoints and save their individuals.",
    no_args_is_help=False,
    add_completion=False,
    # '-h' as well as '--help', for the app and every command
    context_settings={'help_option_names': ['-h', '--help']},
)

SUFFIXES = ('.json', '.json.gz')


def _fail(message: str) -> None:
    """Logs an error and leaves with exit status 1."""
    byron_logging.error("%s", message)
    raise typer.Exit(code=1)


def _read(path: Path) -> dict | None:
    """The data of a checkpoint, or None if the file is not one."""
    if not path.name.endswith(SUFFIXES) or not path.is_file():
        return None
    try:
        data = Jsonable.load_status(path)
    except OSError, ValueError, EOFError:
        return None
    return data if isinstance(data, dict) and data.get('format') == POPULATION_FORMAT else None


def _resolve(checkpoint: str | None) -> Path:
    """The file of a checkpoint: a file, or the latest match of a template.

    Without a name, the latest checkpoint named by the global option
    `$checkpoint_file` in the current directory.
    """
    if checkpoint is not None and not _fields(checkpoint):
        return Path(checkpoint)
    latest = Checkpointer(checkpoint or True, 'byron').latest
    if latest is None:
        _fail(f"No checkpoint found: expected a file named {checkpoint or 'by the global option $checkpoint_file'}")
    assert latest is not None
    return latest


def _load(checkpoint: str | None) -> tuple[Path, dict]:
    """The file and the data of a checkpoint, or a failure."""
    path = _resolve(checkpoint)
    if not path.exists():
        _fail(f"No such file {path}: expected a checkpoint")
    data = _read(path)
    if data is None:
        _fail(f"Not a Byron checkpoint: {path}: expected format {POPULATION_FORMAT!r}")
    assert data is not None
    return path, data


def _compare(a: FitnessABC | None, b: FitnessABC | None) -> int:
    """Compares two fitness values, best first, None last."""
    if a is None or b is None:
        return (a is None) - (b is None)
    return -1 if a > b else 1 if b > a else 0


def _ranked(individuals: list[dict]) -> list[tuple[dict, FitnessABC | None]]:
    """The individuals with their fitness, ranked best first."""
    pairs = [(i, fitness_from_json(i.get('fitness'))) for i in individuals]
    return sorted(pairs, key=cmp_to_key(lambda x, y: _compare(x[1], y[1])))


def _best(data: dict) -> FitnessABC | None:
    """The best fitness of a checkpoint, or None."""
    ranked = _ranked(data['individuals'])
    return ranked[0][1] if ranked else None


def _phenotypes(path: Path, data: dict) -> dict[int, str]:
    """The phenotype of each individual of a checkpoint, by id.

    Every checkpoint holds them; a file without them was written by an older
    version of Byron, which could leave them out.
    """
    if not all('phenotype' in i for i in data['individuals']):
        _fail(
            f"Checkpoint {path} holds no phenotypes: expected a complete checkpoint"
            + " — load it and save it again with 'byron.ea.save_checkpoint'"
        )
    return {i['id']: i['phenotype'] for i in data['individuals']}


@app.callback(invoke_without_command=True)
def default(ctx: typer.Context) -> None:
    """Without a command, lists the checkpoints in the current directory."""
    if ctx.invoked_subcommand is None:
        list_checkpoints(Path('.'), recursive=False)


@app.command('list')
def list_checkpoints(
    directory: Annotated[Path, typer.Argument(help="Directory to search.")] = Path('.'),
    recursive: Annotated[bool, typer.Option('--recursive', '-r', help="Search the subdirectories too.")] = False,
) -> None:
    """Lists the checkpoints in a directory, most recent first."""
    if not directory.is_dir():
        _fail(f"No such directory {directory}: expected a directory to search")
    candidates = (p for p in (directory.rglob('*') if recursive else directory.iterdir()))
    found = [(p, d) for p in candidates if (d := _read(p)) is not None]
    if not found:
        byron_logging.info("No checkpoints in %s", directory)
        return
    found.sort(key=lambda pd: pd[0].stat().st_mtime, reverse=True)
    table = Table(title=f"Checkpoints in {directory}")
    # the names are never cut, the other columns shrink
    table.add_column('File', no_wrap=True, min_width=max(len(str(p.relative_to(directory))) for p, _ in found))
    for column in ('Gen', 'Size', 'Best', 'Byron', 'Modified'):
        table.add_column(column, justify='right' if column in ('Gen', 'Size') else 'left', no_wrap=True)
    for path, data in found:
        modified = datetime.fromtimestamp(path.stat().st_mtime).strftime('%Y-%m-%d %H:%M')
        table.add_row(
            str(path.relative_to(directory)),
            str(data['generation']),
            str(len(data['individuals'])),
            str(_best(data)),
            data.get('byron_version', '?'),
            modified,
        )
    byron_logging._console.print(table)


@app.command('show')
def show(
    checkpoint: Annotated[str | None, typer.Argument(help="File, or template such as 'run_{generation}.json'.")] = None,
    top: Annotated[int, typer.Option('--top', '-n', help="Number of individuals to show (0 for all).")] = 10,
) -> None:
    """Shows a checkpoint and its best individuals."""
    path, data = _load(checkpoint)
    console = byron_logging._console
    console.print(
        f"[bold]{path}[/]: generation {data['generation']}, {len(data['individuals'])} individuals,"
        + f" saved by Byron {data.get('byron_version', '?')}"
    )
    table = Table()
    for column in ('Rank', 'Id', 'Fitness', 'Birth', 'Age', 'Operator', 'Lines'):
        table.add_column(column, justify='left' if column in ('Fitness', 'Operator') else 'right')
    ranked = _ranked(data['individuals'])
    for rank, (individual, fitness) in enumerate(ranked[:top] if top > 0 else ranked, start=1):
        age = individual.get('age', dict())
        phenotype = individual.get('phenotype')
        table.add_row(
            str(rank),
            str(individual['id']),
            str(fitness),
            str(age.get('birth', '')),
            str(age.get('apparent_age', '')),
            str(individual.get('lineage', dict()).get('operator') or ''),
            '' if phenotype is None else str(len(phenotype.splitlines())),
        )
    console.print(table)


@app.command('export')
def export(
    checkpoint: Annotated[str, typer.Argument(help="File, or template such as 'run_{generation}.json'.")],
    directory: Annotated[Path, typer.Argument(help="Directory for the individuals, created if needed.")],
    best: Annotated[int | None, typer.Option('--best', '-b', help="Save only the N best individuals.")] = None,
    ids: Annotated[list[int] | None, typer.Option('--id', help="Save only this individual (repeatable).")] = None,
    name: Annotated[
        str | None,
        typer.Option(
            help="Whole name of each file, a template of {rank}, {id} and {generation}, e.g. 'ind_{id}.go';"
            + " it sets the type to ''. Default: individual_{rank:03d}_{id}, with the type as extension."
        ),
    ] = None,
    type_: Annotated[
        str | None,
        typer.Option('--type', '-t', help="Type of the files, i.e. their extension, e.g. 'go' or 's' (default: txt)."),
    ] = None,
    force: Annotated[bool, typer.Option('--force', '-f', help="Overwrite existing files.")] = False,
) -> None:
    """Saves the individuals of a checkpoint, one per file, best first.

    An 'index.csv' in the directory lists the files, with the id, the fitness,
    the birth, the age and the operator of each individual.
    """
    if best is not None and ids:
        _fail("Both '--best' and '--id' given: expected at most one of them")
    path, data = _load(checkpoint)
    ranked = list(enumerate(_ranked(data['individuals']), start=1))
    if ids:
        missing = sorted(set(ids) - {i['id'] for _, (i, _) in ranked})
        if missing:
            _fail(f"No individual {', '.join(map(str, missing))} in {path}: expected the id of an individual")
        ranked = [r for r in ranked if r[1][0]['id'] in ids]
    elif best is not None:
        ranked = ranked[:best]
    phenotypes = _phenotypes(path, data)
    # NOTE[CC]: '--name' is the whole name, and sets the type to ''
    # (20-dec-2026)
    if name is not None and type_ is not None:
        byron_logging.warning("Both '--name' and '--type' given: the type %r is ignored — put it in the name", type_)
    if name is None:
        # 'go' and '.go' alike; an empty type gives no extension
        extension = ('txt' if type_ is None else type_).lstrip('.')
        name = 'individual_{rank:03d}_{id}' + (f'.{extension}' if extension else '')

    files = list()
    for rank, (individual, fitness) in ranked:
        try:
            filename = name.format(rank=rank, id=individual['id'], generation=data['generation'])
        except (KeyError, IndexError, ValueError) as problem:
            _fail(f"Malformed name {name!r}: {problem} — use {{rank}}, {{id}} and {{generation}}")
            raise  # never reached, _fail leaves
        files.append((directory / filename, rank, individual, fitness))
    existing = [str(f) for f, *_ in files if f.exists()]
    if existing and not force:
        _fail(f"Files already exist, e.g. {existing[0]}: expected new files — pass '--force' to overwrite them")

    directory.mkdir(parents=True, exist_ok=True)
    for file, _, individual, _ in files:
        file.write_text(phenotypes[individual['id']])
    with open(directory / 'index.csv', 'w', newline='') as index:
        writer = csv.writer(index)
        writer.writerow(['file', 'rank', 'id', 'fitness', 'birth', 'age', 'operator'])
        for file, rank, individual, fitness in files:
            age = individual.get('age', dict())
            operator = individual.get('lineage', dict()).get('operator') or ''
            writer.writerow(
                [file.name, rank, individual['id'], fitness, age.get('birth'), age.get('apparent_age'), operator]
            )
    byron_logging.info(
        "Saved %d individuals of %s (generation %s) to %s", len(files), path, data['generation'], directory
    )


@app.command('version')
def version() -> None:
    """Shows the version of Byron."""
    v, d = byron.__version__.rsplit('.', maxsplit=1)
    byron_logging._console.print(f'Byron v{v} "{byron.__codename__}" ({d} @ {byron.__date__})')
    byron_logging._console.print(byron.__copyright__)


def main() -> None:
    """Runs the command line (the entry point of the command ``byron``)."""
    app()


if __name__ == '__main__':
    main()
