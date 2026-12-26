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
``byron --help`` for the other commands. It needs no grammar written in
Python (``x = byron.g....``): a checkpoint is the whole state of a run, and
holds its grammar (the description of its elements, from the top frame) with
the population; each command takes the grammar from the file it reads, so
checkpoints of different grammars can be handled side by side.
"""

# NOTE[GX]: Required for Python 3.13 compatibility (26-dec-2026)
from __future__ import annotations

__all__ = ['app', 'main']

import csv
import re
from datetime import datetime
from functools import cmp_to_key
from pathlib import Path
from typing import Annotated, Any

try:
    import typer
except ImportError as problem:  # the extra 'cli' is missing
    raise SystemExit("byron: Typer is not installed: expected the extra 'cli' — pip install 'byron[cli]'") from problem
import networkx as nx
from rich.table import Table

import byron
from byron import logging as byron_logging
from byron.classes.evaluator import EvaluatorABC
from byron.classes.fitness import FitnessABC
from byron.classes.jsonable import Jsonable
from byron.classes.population import POPULATION_FORMAT, Population
from byron.ea.checkpoint import Checkpointer, _fields
from byron.fitness import fitness_from_json
from byron.global_symbols import FRAME, LINK, MACRO, SYNTAX, matplotlib_available

app = typer.Typer(
    help="Byron, an evolutionary source-code fuzzer: inspect checkpoints, save and plot their individuals.",
    no_args_is_help=False,
    add_completion=False,
    # '-h' as well as '--help', for the app and every command
    context_settings={'help_option_names': ['-h', '--help']},
)

SUFFIXES = ('.json', '.json.gz')

_CHECKPOINT = Annotated[
    str | None,
    typer.Option(
        '--checkpoint',
        '-c',
        help="File, or template such as 'run_{generation}.json' (default: the most recent in the current directory).",
    ),
]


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
    # NOTE[GX]: Required for Python 3.13 compatibility (26-dec-2026)
    except (OSError, ValueError, EOFError):
        return None
    return data if isinstance(data, dict) and data.get('format') == POPULATION_FORMAT else None


def _recency(path: Path, data: dict) -> tuple[int, int, str]:
    """Sort key of a checkpoint, the greater the more recent."""
    # NOTE[GX]: break the ties of the modification time with the generation
    # and the name, so the choice never depends on the directory order
    # (24-dec-2026)
    return path.stat().st_mtime_ns, data['generation'], path.name


def _resolve(checkpoint: str | None) -> Path:
    """The file of a checkpoint: a file, or the latest match of a template.

    Without a name, the most recently modified checkpoint in the current
    directory; the other ones are logged (INFO) as ignored.
    """
    # NOTE[GX]: the default is the most recent checkpoint in the current
    # directory, the ignored ones are logged (23-dec-2026)
    if checkpoint is not None:
        if not _fields(checkpoint):
            return Path(checkpoint)
        latest = Checkpointer(checkpoint, 'byron').latest
        if latest is None:
            _fail(f"No checkpoint found: expected a file named {checkpoint}")
        assert latest is not None
        return latest
    pairs = ((p, d) for p in Path('.').iterdir() if (d := _read(p)) is not None)
    found = [p for p, d in sorted(pairs, key=lambda pd: _recency(*pd), reverse=True)]
    if not found:
        _fail("No checkpoint found: expected one in the current directory — or name it with --checkpoint")
    for ignored in found[1:]:
        byron_logging.info("Ignoring checkpoint %s: older than %s", ignored, found[0])
    return found[0]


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


def _operator_name(individual: dict) -> str:
    """The name of the operator that created a saved individual, or ''."""
    # the module is dropped, for the reader (see registry.operator_key)
    return (individual.get('lineage', dict()).get('operator') or '').rsplit('.', 1)[-1]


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
    found.sort(key=lambda pd: _recency(*pd), reverse=True)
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
    checkpoint: _CHECKPOINT = None,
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
            _operator_name(individual),
            '' if phenotype is None else str(len(phenotype.splitlines())),
        )
    console.print(table)


def _select(
    path: Path, data: dict, best: int | None, ids: list[int] | None
) -> list[tuple[int, dict, FitnessABC | None]]:
    """The individuals asked for, as (rank, individual, fitness), best first.

    All of them, the `best` ones, or those with the given `ids`; fails if both
    are given, or if an id is not in the checkpoint.
    """
    if best is not None and ids:
        _fail("Both '--best' and '--id' given: expected at most one of them")
    ranked = [(rank, i, f) for rank, (i, f) in enumerate(_ranked(data['individuals']), start=1)]
    if ids:
        missing = sorted(set(ids) - {i['id'] for _, i, _ in ranked})
        if missing:
            _fail(f"No individual {', '.join(map(str, missing))} in {path}: expected the id of an individual")
        return [r for r in ranked if r[1]['id'] in ids]
    return ranked if best is None else ranked[:best]


def _files(
    directory: Path,
    data: dict,
    selected: list[tuple[int, dict, FitnessABC | None]],
    name: str | None,
    type_: str | None,
    *,
    stem: str,
    default_type: str,
    force: bool,
) -> list[tuple[Path, int, dict, FitnessABC | None]]:
    """The file of each selected individual: (file, rank, individual, fitness).

    `name` is the whole name, a template of `rank`, `id` and `generation`,
    and sets the type to ''; otherwise the name is `stem` with the type, or
    `default_type`, as extension. Fails on a malformed name, or if a file
    exists and `force` is False.
    """
    # NOTE[GX]: '--name' is the whole name, and sets the type to ''
    # (20-dec-2026)
    if name is not None and type_ is not None:
        byron_logging.warning("Both '--name' and '--type' given: the type %r is ignored — put it in the name", type_)
    if name is None:
        # 'go' and '.go' alike; an empty type gives no extension
        extension = (default_type if type_ is None else type_).lstrip('.')
        name = stem + (f'.{extension}' if extension else '')
    files = list()
    for rank, individual, fitness in selected:
        try:
            filename = name.format(rank=rank, id=individual['id'], generation=data['generation'])
        except (KeyError, IndexError, ValueError) as problem:
            _fail(f"Malformed name {name!r}: {problem} — use {{rank}}, {{id}} and {{generation}}")
            raise  # never reached, _fail leaves
        files.append((directory / filename, rank, individual, fitness))
    existing = [str(f) for f, *_ in files if f.exists()]
    if existing and not force:
        _fail(f"Files already exist, e.g. {existing[0]}: expected new files — pass '--force' to overwrite them")
    return files


class _Missing(dict):
    """The values of a macro, leaving the unknown placeholders as they are."""

    def __missing__(self, key: str) -> str:
        return '{' + key + '}'


def _canonic_ids(individual: dict) -> dict[int, int]:
    """The canonic id of each node of a saved individual.

    As `Node.relabel_to_canonic_form` numbers them: in the depth-first
    preorder of the structure from node zero, i.e., in the order of the
    phenotype, then the nodes it does not reach, in the order of the genome.
    """
    children = {n['id']: n['children'] for n in individual['nodes']}
    order: list[int] = list()
    stack = [0] if 0 in children else []
    while stack:
        node = stack.pop()
        order.append(node)
        stack.extend(reversed(children[node]))
    reached = set(order)
    order += [n['id'] for n in individual['nodes'] if n['id'] not in reached]
    return {old: new for new, old in enumerate(order)}


def _renamed(text: str, ids: dict[int, int]) -> str:
    """A phenotype with its nodes renamed, e.g. `n92780` to `n4`.

    The dump names a node `n` and its id; only the names of the nodes of the
    individual are changed, in one pass.
    """
    return re.sub(r'\bn(\d+)\b', lambda m: f'n{ids.get(int(m[1]), m[1])}', text)


def _current_form(elements: list[dict], ref: Any, parameter: dict) -> tuple[Any, dict]:
    """The number in the grammar and the data of the form of a parameter.

    A saved alternative of parameters holds the index of its form and the
    data of that parameter, which may be an alternative too; any other
    parameter is returned as it is.
    """
    while 'form' in parameter:
        alternatives = elements[ref].get('alternatives') if isinstance(ref, int) else None
        ref = alternatives[parameter['form']] if alternatives and parameter['form'] is not None else None
        parameter = parameter.get('parameter', dict())
    return ref, parameter


def _macro_text(elements: list[dict], node: dict, ids: dict[int, int]) -> str:
    """The text of a macro node, rebuilt from the description of the grammar.

    Nodes are named as in the dump, `n` and their id in `ids`; a reference
    shows the name of its target, a choice its alternative, and an
    alternative of parameters its current form. A placeholder
    that cannot be filled is left as it is.
    """
    element = elements[node['element']]
    values = _Missing(_node=f"n{ids[node['id']]}")
    for key, parameter in node.get('parameters', dict()).items():
        # NOTE[GX]: the alternatives of parameters were left as they are
        # (25-dec-2026)
        ref, parameter = _current_form(elements, element.get('parameters', dict()).get(key), parameter)
        if 'target' in parameter:
            values[key] = (
                '?' if parameter['target'] is None else f"n{ids.get(parameter['target'], parameter['target'])}"
            )
        elif 'index' in parameter:
            alternatives = elements[ref].get('alternatives') if isinstance(ref, int) else None
            values[key] = alternatives[parameter['index']] if alternatives else parameter['index']
        elif 'value' in parameter:
            values[key] = parameter['value']
    try:
        return element['text'].format_map(values)
    # NOTE[GX]: Required for Python 3.13 compatibility (26-dec-2026)
    except (KeyError, IndexError, ValueError, TypeError):
        return element['text']


def _genome(
    data: dict, individual: dict, ids: dict[int, int]
) -> tuple[nx.MultiDiGraph, dict[int, int], dict[int, str]]:
    """The genome of a saved individual, its colors and the text of its macros.

    The genome holds only what the plots need: the `_type` of each node
    (`MACRO` or `FRAME`, from the description of the grammar) and of each
    edge (`SYNTAX` for the children, in order, `LINK` for references).
    The nodes are numbered by `ids`; each element of the grammar gets its own
    color.
    """
    elements = data['grammar']['elements']
    graph = nx.MultiDiGraph()
    colors: dict[int, int] = dict()
    known: dict[int | str, int] = dict()
    texts: dict[int, str] = dict()
    for node in individual['nodes']:
        element, n = node['element'], ids[node['id']]
        # node zero, the root, is a macro as in an Individual
        macro = element == 'zero' or elements[element]['kind'] == 'macro'
        graph.add_node(n, _type=MACRO if macro else FRAME)
        colors[n] = known.setdefault(element, len(known))
        if macro and element != 'zero':
            texts[n] = _macro_text(elements, node, ids)
    for node in individual['nodes']:
        for child in node['children']:
            graph.add_edge(ids[node['id']], ids[child], _type=SYNTAX)
        for parameter in node.get('parameters', dict()).values():
            _, parameter = _current_form(elements, None, parameter)
            if parameter.get('target') is not None:
                graph.add_edge(ids[node['id']], ids[parameter['target']], _type=LINK)
    return graph, colors, texts


FORMATS = ('src', 'forest', 'lgp')


def _format(value: str) -> str:
    """The format named by a prefix of 'src', 'forest' or 'lgp', e.g. 'f'."""
    matches = [f for f in FORMATS if value and f.startswith(value.lower())]
    if len(matches) != 1:
        raise typer.BadParameter(f"{value!r}: expected one of {', '.join(FORMATS)}, or a prefix of one, e.g. 'f'")
    return matches[0]


@app.command('export')
def export(
    checkpoint: _CHECKPOINT = None,
    directory: Annotated[
        Path,
        typer.Option('--output', '-o', help="Directory for the files, created if needed (default: the current one)."),
    ] = Path('.'),
    format_: Annotated[
        str,
        typer.Option(
            '--format',
            '-f',
            callback=_format,
            help="What to save: src (the phenotype), forest or lgp (images); a prefix is enough, e.g. -ff.",
        ),
    ] = 'src',
    best: Annotated[int | None, typer.Option('--best', '-b', help="Only the N best individuals.")] = None,
    ids: Annotated[list[int] | None, typer.Option('--id', help="Only this individual (repeatable).")] = None,
    normalize: Annotated[
        bool, typer.Option(help="Number the nodes in the order of the phenotype (n1, n2…), not as saved.")
    ] = True,
    name: Annotated[
        str | None,
        typer.Option(
            help="Whole name of each file, a template of {rank}, {id} and {generation}, e.g. 'ind_{id}.go';"
            + " it sets the type to ''."
        ),
    ] = None,
    type_: Annotated[
        str | None,
        typer.Option(
            '--type', '-t', help="Type of the files, i.e. their extension, e.g. 'go' (default: txt, or png for images)."
        ),
    ] = None,
    zoom: Annotated[float, typer.Option('--zoom', '-z', help="Scale factor of the images.")] = 1.0,
    force: Annotated[bool, typer.Option('--force', help="Overwrite existing files.")] = False,
) -> None:
    """Saves the individuals of a checkpoint, one per file, best first.

    With '-f src', the default, the phenotypes, named individual_{rank:03d}_{id}
    with the type as extension; with '-f forest' or '-f lgp', the images of
    the individuals, as 'as_forest' and 'as_lgp' draw them, named
    individual_{rank:03d}_{id}_forest.png or ..._lgp.png. An 'index.csv' in the
    directory lists the files, with the id, the fitness, the birth, the age
    and the operator of each individual.
    """
    path, data = _load(checkpoint)
    selected = _select(path, data, best, ids)
    if format_ == 'src':
        stem, default_type = 'individual_{rank:03d}_{id}', 'txt'
    else:
        stem, default_type = f'individual_{{rank:03d}}_{{id}}_{format_}', 'png'
    files = _files(directory, data, selected, name, type_, stem=stem, default_type=default_type, force=force)
    if format_ == 'src':
        phenotypes = _phenotypes(path, data)
    elif not matplotlib_available:
        _fail("Images need matplotlib: expected it installed — pip install 'byron[all]'")

    directory.mkdir(parents=True, exist_ok=True)
    # NOTE[GX]: one command for the phenotypes and the images, with the nodes
    # numbered as in the canonic form by default (20-dec-2026)
    with byron_logging.start_progress(f"Exporting ({format_})", total=len(files)):
        for count, (file, _, individual, _) in enumerate(files, start=1):
            renumber = _canonic_ids(individual) if normalize else {n['id']: n['id'] for n in individual['nodes']}
            if format_ == 'src':
                text = phenotypes[individual['id']]
                # NOTE[GX]: UTF-8 whatever the locale (25-dec-2026)
                file.write_text(_renamed(text, renumber) if normalize else text, encoding='utf-8')
            else:
                _draw(format_, data, individual, renumber, file, zoom)
            byron_logging.progress(completed=count)
    # NOTE[GX]: UTF-8 whatever the locale (25-dec-2026)
    with open(directory / 'index.csv', 'w', encoding='utf-8', newline='') as index:
        writer = csv.writer(index)
        writer.writerow(['file', 'rank', 'id', 'fitness', 'birth', 'age', 'operator'])
        for file, rank, individual, fitness in files:
            age = individual.get('age', dict())
            operator = _operator_name(individual)
            writer.writerow(
                [file.name, rank, individual['id'], fitness, age.get('birth'), age.get('apparent_age'), operator]
            )
    byron_logging.info(
        "Saved %d individuals of %s (generation %s, %s) to %s", len(files), path, data['generation'], format_, directory
    )


def _draw(kind: str, data: dict, individual: dict, ids: dict[int, int], file: Path, zoom: float) -> None:
    """Draws a saved individual as a forest or as LGP, in an image file.

    The genome is rebuilt from the checkpoint alone (`_genome`), with the
    nodes numbered by `ids`; Matplotlib draws without a window.
    """
    import matplotlib.pyplot as plt

    from byron.classes._individual_as import forest_figure, lgp_figure

    plt.switch_backend('agg')  # files only, no window
    graph, colors, texts = _genome(data, individual, ids)
    figure = forest_figure(graph, colors, zoom, texts) if kind == 'forest' else lgp_figure(graph, colors, texts, zoom)
    figure.savefig(file, bbox_inches='tight')
    plt.close(figure)


@app.command('operators')
def operators(checkpoint: _CHECKPOINT = None) -> None:
    """Shows the statistics of the genetic operators saved in a checkpoint."""
    from byron.registry import match_operators
    from byron.status import get_operators, operators_stats

    _, data = _load(checkpoint)
    saved = data.get('state', dict()).get('operators', dict())
    for key, op in match_operators(saved, get_operators()).items():
        op.stats.from_json(saved[key])
    operators_stats(byron_logging._console)


@app.command('picker')
def picker(
    checkpoint: _CHECKPOINT = None,
    inactive: Annotated[
        bool, typer.Option('--inactive', help="Show also the operators that cannot be picked.")
    ] = False,
) -> None:
    """Shows the status of the operator picker saved in a checkpoint."""
    from byron.ea.operator_picker import OperatorPicker
    from byron.registry import match_operators
    from byron.status import get_operators

    path, data = _load(checkpoint)
    ea_state = data.get('ea_state', dict())
    state = ea_state.get('operator_picker')
    if not state:
        _fail(f"No state of the operator picker in {path}: expected a checkpoint saved by simple_ea")
    operators = list(match_operators(state['arms'], get_operators()).values())
    saved = OperatorPicker.from_saved(operators, ea_state.get('operator_picker_init', dict()), state)
    byron_logging._console.print(saved.table(inactive=inactive))


class _SavedEvaluator(EvaluatorABC):
    """An evaluator that only holds the statistics saved in a checkpoint."""

    def __init__(self, name: str) -> None:
        super().__init__()
        self._name = name

    def __str__(self) -> str:
        return self._name

    def evaluate_population(self, population: Population) -> None:
        """Not supported: the saved evaluator can not evaluate."""
        raise NotImplementedError


def _saved_evaluator(checkpoint: str | None) -> _SavedEvaluator:
    """The evaluator of the statistics saved in a checkpoint, or a failure."""
    path, data = _load(checkpoint)
    stats = data.get('ea_state', dict()).get('evaluator_stats')
    if not stats:
        _fail(f"No statistics of the evaluator in {path}: expected a checkpoint saved by a recent simple_ea")
    evaluator = _SavedEvaluator(stats.get('name', 'Evaluator'))
    evaluator.stats_from_json(stats)
    return evaluator


@app.command('time')
def time_(checkpoint: _CHECKPOINT = None) -> None:
    """Shows the statistics of the evaluation times saved in a checkpoint."""
    _saved_evaluator(checkpoint).time_stats(byron_logging._console)


@app.command('fitness')
def fitness(checkpoint: _CHECKPOINT = None) -> None:
    """Shows the statistics of the fitness values saved in a checkpoint."""
    _saved_evaluator(checkpoint).fitness_stats(byron_logging._console)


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
