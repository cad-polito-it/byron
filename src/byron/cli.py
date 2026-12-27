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
Without arguments, it lists the files that it handles in the current
directory, i.e., the checkpoints and the files saved by a `ProblemLog`;
``byron checkpoint`` (or ``byron cp``) handles the former, and ``byron
problems`` (or ``byron p``) the latter, with the same actions and options,
shown by ``--help``. What to do is a flag of the command. It
needs no grammar written in Python (``x = byron.g....``): a checkpoint is the
whole state of a run, and holds its grammar (the description of its elements,
from the top frame) with the population; each command takes the grammar from
the file it reads, so checkpoints of different grammars can be handled side by
side.
"""

# NOTE[GX]: Required for Python 3.13 compatibility (26-dec-2026)
from __future__ import annotations

__all__ = ['app', 'main']

import gzip
import json
import re
import zlib
from dataclasses import dataclass, field
from datetime import datetime
from functools import cmp_to_key
from pathlib import Path
from typing import Annotated, Any

try:
    import typer
except ImportError as problem:  # the extra 'cli' is missing
    raise SystemExit("byron: Typer is not installed: expected the extra 'cli' — pip install 'byron[cli]'") from problem
import networkx as nx
from rich.markup import escape
from rich.table import Table
from rich.text import Text

import byron
from byron import logging as byron_logging
from byron.classes.evaluator import EvaluatorABC, _format_seconds, _has_nan
from byron.classes.fitness import FitnessABC
from byron.classes.jsonable import Jsonable
from byron.classes.population import POPULATION_FORMAT, Population
from byron.classes.problems import PROBLEMS_FORMAT
from byron.fitness import fitness_from_json
from byron.global_symbols import FRAME, LINK, MACRO, SYNTAX, matplotlib_available

app = typer.Typer(
    help="Byron, an evolutionary source-code fuzzer: inspect checkpoints and problems, save and plot individuals.",
    no_args_is_help=False,
    add_completion=False,
    # '-h' as well as '--help', for the app and every command
    context_settings={'help_option_names': ['-h', '--help']},
)

SUFFIXES = ('.json', '.json.gz')

# the files that `byron` handles: their format and their type for the user
_TYPES = {POPULATION_FORMAT: 'checkpoint', PROBLEMS_FORMAT: 'problems'}

# the format is the first thing written in a file, this is enough to find it
_HEAD_CHARS = 256


def _fail(message: str) -> None:
    """Logs an error and leaves with exit status 1."""
    byron_logging.error("%s", message)
    raise typer.Exit(code=1)


def _read(path: Path, format_: str = POPULATION_FORMAT) -> dict | None:
    """The data of a checkpoint, or None if the file is not one.

    With another `format_`, the data of a file with that format.
    """
    if not path.name.endswith(SUFFIXES) or not path.is_file():
        return None
    try:
        data = Jsonable.load_status(path)
    # NOTE[CC]: a corrupt .gz raises zlib.error, which stopped the listing
    # (27-dec-2026)
    # NOTE[GX]: Required for Python 3.13 compatibility (26-dec-2026)
    except (OSError, ValueError, EOFError, zlib.error):
        return None
    return data if isinstance(data, dict) and data.get('format') == format_ else None


def _sniff(path: Path) -> str | None:
    """Guesses the format of a file from its beginning, without loading it.

    The check is very coarse: the `format` must be the first item of the file,
    as `byron` writes it, and the rest is not looked at.

    Parameters
    ----------
    path
        The file, whose name must end with one of `SUFFIXES`

    Returns
    -------
    str | None
        One of the formats of `_TYPES`, or ``None`` for any other file.
    """
    if not path.name.endswith(SUFFIXES) or not path.is_file():
        return None
    opener = gzip.open if path.name.endswith('.gz') else open
    try:
        # only what is read is decompressed
        with opener(path, 'rt', encoding='utf-8') as file:
            head = file.read(_HEAD_CHARS)
    except (OSError, ValueError, EOFError, zlib.error):
        return None
    match = re.match(r'\s*\{\s*"format"\s*:\s*"([^"]*)"', head)
    return match[1] if match and match[1] in _TYPES else None


def _recency(path: Path, data: dict) -> tuple[int, int, str]:
    """Sort key of a file, the greater the more recent."""
    # NOTE[GX]: break the ties of the modification time with the generation
    # and the name, so the choice never depends on the directory order
    # (24-dec-2026)
    return path.stat().st_mtime_ns, data.get('generation', 0), path.name


def _find(*formats: str) -> list[tuple[Path, dict]]:
    """The files of the current directory with their data, latest first.

    Only the files that seem to have one of the `formats` are loaded.
    """
    found = [
        (p, d)
        for p in Path('.').iterdir()
        if (format_ := _sniff(p)) in formats and format_ is not None and (d := _read(p, format_)) is not None
    ]
    return sorted(found, key=lambda pd: _recency(*pd), reverse=True)


def _load(file: Path | None, format_: str = POPULATION_FORMAT) -> tuple[Path, dict]:
    """A file and its data, or a failure.

    Without a name, the most recent file with that format in the current
    directory; the other ones are logged (DEBUG) as ignored.
    """
    # NOTE[GX]: the default is the most recent file in the current directory,
    # the ignored ones are logged, at DEBUG (27-dec-2026)
    type_ = _TYPES[format_]
    if file is None:
        found = _find(format_)
        if not found:
            _fail(f"No {type_} found: expected a file in the current directory — or name it with '--file'")
        for ignored, _ in found[1:]:
            byron_logging.debug("Ignoring %s: older than %s", ignored, found[0][0])
        return found[0]
    if not file.exists():
        _fail(f"No such file {file}: expected a file of type '{type_}'")
    data = _read(file, format_)
    if data is None:
        _fail(f"Not a file of type '{type_}': {file}: expected format {format_!r}")
    assert data is not None
    return file, data


def _compare(a: FitnessABC | None, b: FitnessABC | None) -> int:
    """Compares two fitness values, best first, None and NaN last."""
    # NOTE[GX]: NaN last, as it can not be compared (27-dec-2026)
    is_missing, is_other_missing = (f is None or _has_nan(f) for f in (a, b))
    if is_missing or is_other_missing:
        return is_missing - is_other_missing
    assert a is not None and b is not None
    return -1 if a > b else 1 if b > a else 0


def _operator_name(individual: dict) -> str:
    """The name of the operator that created a saved individual, or ''."""
    # the module is dropped, for the reader (see registry.operator_key)
    return (individual.get('lineage', dict()).get('operator') or '').rsplit('.', 1)[-1]


@dataclass(kw_only=True, slots=True)
class _Record:
    """An individual saved in a file, of either type.

    Attributes
    ----------
    individual
        The data of the individual.
    fitness
        Its fitness, `None` if it has none.
    problems
        What is known of its problems, as saved by a `ProblemLog`; one of the
        slowest individuals has also a problem of kind ``slow``.
    """

    individual: dict
    fitness: FitnessABC | None
    problems: list[dict] = field(default_factory=list)


def _records(data: dict) -> list[_Record]:
    """The individuals in the data of a file of `_TYPES`, each one once.

    The best ones come first; those without a valid fitness are the last, in
    the order of the file. The position in the list, from 1, is the number
    `n` that the user sees.
    """
    # NOTE[GX]: the same list for checkpoints and problems (27-dec-2026)
    if data['format'] == POPULATION_FORMAT:
        saved = [(i, None) for i in data['individuals']]
    else:
        saved = [
            (i, {k: v for k, v in e.items() if k != 'individuals'}) for e in data['problems'] for i in e['individuals']
        ]
        for slow in data['slowest']:
            reason = _format_seconds(slow['seconds']) + (", an outlier" if slow['outlier'] else '')
            saved.append((slow['individual'], {'kind': 'slow', 'reason': reason, 'seconds': slow['seconds']}))
    records: dict[int, _Record] = dict()
    for individual, problem in saved:
        fitness = fitness_from_json(individual.get('fitness'))
        record = records.setdefault(individual['id'], _Record(individual=individual, fitness=fitness))
        if problem is not None:
            record.problems.append(problem)
    return sorted(records.values(), key=cmp_to_key(lambda a, b: _compare(a.fitness, b.fitness)))


def _file_size(size: int) -> str:
    """Formats the size of a file as an integer with its unit, e.g. '12 KiB'."""
    value = float(size)
    for unit in ('B', 'KiB', 'MiB', 'GiB'):
        # rounded, so that it never shows as '1024'
        if round(value) < 1024:
            break
        value /= 1024
    else:
        unit = 'TiB'
    return f'{value:.0f} {unit}'


# NOTE[GX]: plain 'byron' lists all the files it handles, not only the
# checkpoints; alphabetic order, with the ignored files dimmed (27-dec-2026)
def list_files(*formats: str) -> None:
    """Lists the files with the given formats in the current directory.

    The files are in alphabetic order. Those that are ignored without
    `--file`, i.e., all but the most recent one of each type, are dimmed.
    """
    found = _find(*formats)
    if not found:
        byron_logging.info("No %s in the current directory", ' or '.join(_TYPES[f] for f in formats))
        return
    # the first of each type, as the most recent ones come first
    defaults = {d['format']: p for p, d in reversed(found)}
    # the whole path, but for the home directory
    here = Path.cwd()
    directory = Path('~', here.relative_to(Path.home())) if here.is_relative_to(Path.home()) else here
    table = Table(title=f"Byron files in {escape(str(directory))}", caption="dimmed: ignored, unless named with --file")
    # the names are never cut, the other columns shrink
    table.add_column('Filename', no_wrap=True, min_width=max(len(p.name) for p, _ in found))
    for column in ('Size', 'Modified', 'Type', 'Individuals'):
        table.add_column(column, justify='right' if column in ('Size', 'Individuals') else 'left', no_wrap=True)
    for path, data in sorted(found, key=lambda pd: (pd[0].name.lower(), pd[0].name)):
        status = path.stat()
        table.add_row(
            escape(path.name),
            _file_size(status.st_size),
            datetime.fromtimestamp(status.st_mtime).strftime('%Y-%m-%d %H:%M'),
            _TYPES[data['format']],
            str(len(_records(data))),
            style=None if path == defaults[data['format']] else 'dim',
        )
    byron_logging._console.print(table)


def _totals(data: dict) -> list[str]:
    """How many problems of each kind occurred, the most frequent first.

    If some were only counted (see `max_per_kind` in `ProblemLog`), it tells
    how many were saved. Empty for a checkpoint.
    """
    # NOTE[GX]: the list showed the problems saved only (27-dec-2026)
    totals = list()
    for kind, total in sorted(data.get('counts', dict()).items(), key=lambda kt: -kt[1]):
        # an entry stands for all the occurrences of the same problem
        saved = [e['count'] for e in data['problems'] if e['kind'] == kind]
        totals.append(f"{kind}: {total}" + (f" (only {len(saved)} saved)" if sum(saved) < total else ''))
    return totals


def list_individuals(file: Path | None = None, format_: str = POPULATION_FORMAT) -> None:
    """Lists the individuals in a file, the same way for all the types."""
    path, data = _load(file, format_)
    console = byron_logging._console
    summary = [f"saved by Byron {data.get('byron_version', '?')}", *_totals(data)]
    console.print(f"[bold]{escape(str(path))}[/]: {escape(', '.join(summary))}", highlight=False)
    table = Table()
    for column in ('n', 'id', 'Fitness', 'Birth', 'Operator', 'Lines', 'Problem'):
        is_text = column in ('Fitness', 'Operator', 'Problem')
        # in a narrow terminal, only the long columns shrink
        is_long = column in ('Operator', 'Problem')
        table.add_column(column, justify='left' if is_text else 'right', no_wrap=not is_long, overflow='ellipsis')
    for n, record in enumerate(_records(data), start=1):
        phenotype = record.individual.get('phenotype')
        # the first line only, a reason may be long
        problems = [f"{p['kind']}: {(p['reason'].splitlines() or [''])[0]}" for p in record.problems]
        table.add_row(
            str(n),
            str(record.individual['id']),
            'n.a.' if record.fitness is None else escape(str(record.fitness)),
            str(record.individual.get('age', dict()).get('birth', 'n.a.')),
            _operator_name(record.individual) or 'n.a.',
            'n.a.' if phenotype is None else str(len(phenotype.splitlines())),
            escape('\n'.join(problems)) or 'n.a.',
        )
    console.print(table)


def _select(path: Path, records: list[_Record], number: str) -> _Record:
    """The individual named by the user, or a failure.

    `number` is an id, as ``i42`` or ``42``, or a position in the list of the
    individuals, as ``n1``.
    """
    match = re.fullmatch(r'([in]?)(\d+)', number.strip().lower())
    if match is None:
        _fail(f"Invalid individual {number!r}: expected an id, e.g. 'i42' or '42', or a number in the list, e.g. 'n1'")
        raise AssertionError  # never reached, _fail leaves
    value = int(match[2])
    if match[1] == 'n':
        chosen = records[value - 1] if 0 < value <= len(records) else None
    else:
        chosen = next((r for r in records if r.individual['id'] == value), None)
    if chosen is None:
        _fail(f"No individual {number!r} in {path}: expected one of those shown by '--list'")
    assert chosen is not None
    return chosen


def _target(output: str | None, directory: Path, individual: dict, extension: str, suffix: str = '') -> Path:
    """The file for an individual, from the option `--output`.

    Without a name, or with an extension only, the name is `individual-%d` and
    the `suffix`.
    The id of the individual replaces `%d`, or a variant such as `%05d`.
    """
    if output is None:
        output = f'individual-%d{suffix}{extension}'
    elif output.startswith('.') and '/' not in output:
        output = f'individual-%d{suffix}{output}'
    return directory / re.sub(r'%(0?\d*)d', lambda m: f"{individual['id']:{m[1]}d}", output)


def _extension(data: dict, individual: dict) -> str:
    """The extension of the programs, with the dot; '.txt' if not known."""
    # a problem holds the name of the file, a checkpoint the extension
    known = Path(individual.get('file', '')).suffix
    return known or data.get('ea_state', dict()).get('evaluator_stats', dict()).get('extension') or '.txt'


def _check_targets(targets: list[Path], force: bool) -> None:
    """Fails if some files are the same, or exist and `force` is False."""
    if len(set(targets)) < len(targets):
        _fail(f"The same file for several individuals: {targets[0]}: expected '%d' in '--output'")
    existing = [t for t in targets if t.exists()]
    if existing and not force:
        _fail(f"File already exists: {existing[0]}: expected a new one — pass '--force' to overwrite it")


def _write(file: Path, text: str) -> None:
    """Writes a text file, creating its directory if needed."""
    file.parent.mkdir(parents=True, exist_ok=True)
    # NOTE[GX]: UTF-8 whatever the locale (25-dec-2026)
    file.write_text(text, encoding='utf-8')


def _program(data: dict, individual: dict) -> str:
    """The phenotype of a saved individual, with the nodes n1, n2, n3…"""
    phenotype = individual['phenotype']
    if data['format'] == POPULATION_FORMAT:
        return _renamed(phenotype, _canonic_ids(individual))
    # a problem is saved as it was evaluated, i.e., already in this form,
    # which is that of the names in the messages
    return phenotype


REASONS = ('txt', 'json', 'embed', 'none')


def _reason(value: str | None) -> str | None:
    """The value of `--reason` named by a prefix, e.g. 't' for 'txt'."""
    if value is None:
        return None
    matches = [r for r in REASONS if value and r.startswith(value.lower())]
    if len(matches) != 1:
        raise typer.BadParameter(f"{value!r}: expected one of {', '.join(REASONS)}, or a prefix of one, e.g. 't'")
    return matches[0]


def _reason_text(record: _Record) -> Text:
    """All that is known of the problems of an individual, for the reader.

    The styles are for the screen; a file takes the `plain` text.
    """
    # NOTE[GX]: some color, red for the kind only (27-dec-2026)
    text = Text.assemble((f"Individual i{record.individual['id']}\n", 'bold'))
    for problem in record.problems:
        fields = [("Problem", problem['kind'], 'bold red')]
        for key, label in (
            ('reason', "Reason"),
            ('generation', "Generation"),
            ('evaluator', "Evaluator"),
            ('command', "Command"),
        ):
            if problem.get(key) is not None:
                fields.append((label, str(problem[key]), ''))
        if problem.get('count', 1) > 1:
            # the same program had the same problem again
            fields.append(("Occurrences", str(problem['count']), ''))
        if 'returncode' in problem:
            code = problem['returncode']
            fields.append(("Return code", "none, timed out" if code is None else str(code), ''))
        if problem.get('seconds') is not None:
            fields.append(("Time", _format_seconds(problem['seconds']), ''))
        for label, value, style in fields:
            text.append(f"{label}: ", 'cyan').append(f'{value}\n', style)
        for key in ('stdout', 'stderr', 'traceback'):
            if problem.get(key):
                text.append(f"--- {key} ---\n", 'dim')
                text.append(problem[key].rstrip('\n') + '\n')
        text.append("---\n", 'dim')
    return text


def _comment(data: dict, phenotype: str) -> str:
    """The symbol of the comments in the programs of a file, or a failure."""
    if data.get('comment'):
        return data['comment']
    # an older file does not hold it, but the header is a comment
    match = re.match(r'\s*(\S+)\s+Automagically written by Byron', phenotype)
    if match is None:
        _fail("Unknown comment symbol: expected a file that holds it, or its header — use '--reason txt'")
    assert match is not None
    return match[1]


# NOTE[GX]: one function for checkpoints and problems, one file for each
# individual (27-dec-2026)
def export(
    file: Path | None = None,
    format_: str = POPULATION_FORMAT,
    number: str | None = None,
    output: str | None = None,
    output_dir: Path = Path('.'),
    force: bool = False,
    reason: str | None = None,
) -> None:
    """Saves the phenotype of an individual, or of all of them.

    What is known of their problems is shown on the screen, or, depending on
    `reason`, saved in another file ('txt', 'json'), written as comments at
    the top of the program ('embed'), or left out ('none').

    Nothing is written if a file exists, unless `force` is True.
    """
    path, data = _load(file, format_)
    records = _records(data)
    if number is not None:
        records = [_select(path, records, number)]
    texts: dict[Path, str] = dict()
    targets, messages = list(), list()
    for record in records:
        individual = record.individual
        if 'phenotype' not in individual:
            _fail(
                f"No phenotypes in {path}: expected a complete checkpoint"
                + " — load it and save it again with 'byron.ea.save_checkpoint'"
            )
        program = _program(data, individual)
        target = _target(output, output_dir, individual, _extension(data, individual))
        targets.append(target)
        if record.problems and reason != 'none':
            if reason == 'embed':
                symbol = _comment(data, individual['phenotype'])
                comments = [f'{symbol} {line}'.rstrip() for line in _reason_text(record).plain.splitlines()]
                program = '\n'.join([*comments, program])
            elif reason is None:
                messages.append(_reason_text(record))
            else:
                targets.append(target.with_name(f'{target.stem}-reason.{reason}'))
                texts[targets[-1]] = (
                    _reason_text(record).plain
                    if reason == 'txt'
                    else json.dumps({'id': individual['id'], 'problems': record.problems}, ensure_ascii=False, indent=1)
                )
        texts[target] = program
    _check_targets(targets, force)
    for target, text in texts.items():
        _write(target, text)
    for message in messages:
        byron_logging._console.print(message, highlight=False, soft_wrap=True)
    if len(records) == 1:
        byron_logging.info("Saved individual i%d of %s to %s", records[0].individual['id'], path, targets[0])
    else:
        byron_logging.info("Saved %d individuals of %s to %s", len(records), path, output_dir)


def export_image(
    kind: str,
    number: str,
    file: Path | None = None,
    format_: str = POPULATION_FORMAT,
    output: str | None = None,
    output_dir: Path = Path('.'),
    force: bool = False,
) -> None:
    """Saves the image of an individual, as `as_forest` or `as_lgp` draw it.

    `kind` is 'forest' or 'lgp'; the extension sets the format of the image.
    """
    if not matplotlib_available:
        _fail("Images need matplotlib: expected it installed — pip install 'byron[all]'")
    path, data = _load(file, format_)
    individual = _select(path, _records(data), number).individual
    if 'nodes' not in individual or data.get('grammar') is None:
        _fail(f"No genotype for individual i{individual['id']} in {path}: expected one — export its phenotype")
    target = _target(output, output_dir, individual, '.png', f'-{kind}')
    _check_targets([target], force)
    _draw(kind, data, individual, _canonic_ids(individual), target)
    byron_logging.info("Saved the image of individual i%d of %s to %s", individual['id'], path, target)


@app.callback(invoke_without_command=True)
def default(ctx: typer.Context) -> None:
    """Without a command, lists the checkpoints and the problems here."""
    if ctx.invoked_subcommand is None:
        list_files(*_TYPES)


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


def _draw(kind: str, data: dict, individual: dict, ids: dict[int, int], file: Path) -> None:
    """Draws a saved individual as a forest or as LGP, in an image file.

    The genome is rebuilt from the file alone (`_genome`), with the nodes
    numbered by `ids`; Matplotlib draws without a window.
    """
    import matplotlib.pyplot as plt

    from byron.classes._individual_as import forest_figure, lgp_figure

    plt.switch_backend('agg')  # files only, no window
    graph, colors, texts = _genome(data, individual, ids)
    figure = forest_figure(graph, colors, 1.0, texts) if kind == 'forest' else lgp_figure(graph, colors, texts, 1.0)
    format_ = file.suffix.removeprefix('.').lower() or 'png'
    if format_ not in figure.canvas.get_supported_filetypes():
        _fail(f"Unknown format of image '{format_}': expected an extension such as '.png', '.svg' or '.pdf'")
    file.parent.mkdir(parents=True, exist_ok=True)
    figure.savefig(file, format=format_, bbox_inches='tight')
    plt.close(figure)


def operators(file: Path | None = None) -> None:
    """Shows the statistics of the genetic operators saved in a checkpoint."""
    from byron.registry import match_operators
    from byron.status import get_operators, operators_stats

    _, data = _load(file)
    saved = data.get('state', dict()).get('operators', dict())
    for key, op in match_operators(saved, get_operators()).items():
        op.stats.from_json(saved[key])
    operators_stats(byron_logging._console)


def picker(file: Path | None = None) -> None:
    """Shows the status of the operator picker saved in a checkpoint."""
    from byron.ea.operator_picker import OperatorPicker
    from byron.registry import match_operators
    from byron.status import get_operators

    path, data = _load(file)
    ea_state = data.get('ea_state', dict())
    state = ea_state.get('operator_picker')
    if not state:
        _fail(f"No state of the operator picker in {path}: expected a checkpoint saved by simple_ea")
    operators = list(match_operators(state['arms'], get_operators()).values())
    saved = OperatorPicker.from_saved(operators, ea_state.get('operator_picker_init', dict()), state)
    byron_logging._console.print(saved.table())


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


def _saved_evaluator(file: Path | None) -> _SavedEvaluator:
    """The evaluator of the statistics saved in a checkpoint, or a failure."""
    path, data = _load(file)
    stats = data.get('ea_state', dict()).get('evaluator_stats')
    if not stats:
        _fail(f"No statistics of the evaluator in {path}: expected a checkpoint saved by a recent simple_ea")
    evaluator = _SavedEvaluator(stats.get('name', 'Evaluator'))
    evaluator.stats_from_json(stats)
    return evaluator


def time_(file: Path | None = None) -> None:
    """Shows the statistics of the evaluation times saved in a checkpoint."""
    _saved_evaluator(file).time_stats(byron_logging._console)


def fitness(file: Path | None = None) -> None:
    """Shows the statistics of the fitness values saved in a checkpoint."""
    _saved_evaluator(file).fitness_stats(byron_logging._console)


def _action(ctx: typer.Context, actions: dict[str, tuple[str, ...]]) -> str | None:
    """The action asked for with a flag, or None.

    `actions` maps the name of each action, whose flag is the parameter
    `do_NAME`, to the parameters that go with it. Fails if two actions are
    given, or a parameter that does not go with the action.
    """
    # NOTE[GX]: the actions are flags, not commands; none is a choice too
    # (27-dec-2026)
    # (the name of the source, as Typer may come with its own copy of Click)
    given = {
        p.name: max((*p.opts, *p.secondary_opts), key=len)
        for p in ctx.command.params
        if (source := ctx.get_parameter_source(p.name)) is not None and source.name == 'COMMANDLINE'
    }
    chosen = [name for name in given if name.startswith('do_')]
    if len(chosen) > 1:
        _fail(f"Both '{given[chosen[0]]}' and '{given[chosen[1]]}' given: expected at most one action")
    action = chosen[0].removeprefix('do_') if chosen else None
    for name, option in given.items():
        if name not in chosen and (action is None or name not in actions[action]):
            others = ', '.join(f"'--{a.replace('_', '-')}'" for a, names in actions.items() if name in names)
            what = f"does not go with '{given[chosen[0]]}'" if chosen else "needs an action"
            _fail(f"Option '{option}' {what}: expected it with {others}")
    return action


# the parameters that go with each action of both commands
_OUTPUT = ('file', 'output', 'output_dir', 'force')
_ACTIONS: dict[str, tuple[str, ...]] = {
    'list': ('file',),
    'export': _OUTPUT,
    'export_all': _OUTPUT,
    'export_lgp': _OUTPUT,
    'export_forest': _OUTPUT,
}

# no type for the flags, and the actions before their options
_FLAG: dict[str, Any] = {'metavar': ' ', 'show_default': False}
_ACTIONS_PANEL = "Actions (one at most; without one, list the files)"
_OPTIONS_PANEL = "Options of the actions"


def _flag(*names: str, text: str) -> Any:  # (Any: typer.Option returns it)
    """The flag of an action, in its own panel of the help."""
    return typer.Option(*names, help=text, rich_help_panel=_ACTIONS_PANEL, **_FLAG)


def _numbered(*names: str, text: str) -> Any:  # (Any: typer.Option returns it)
    """The option of an action on an individual, in the panel of actions."""
    return typer.Option(*names, metavar='NUM', help=text, rich_help_panel=_ACTIONS_PANEL)


def _setting(*names: str, metavar: str = ' ', text: str) -> Any:  # (Any: typer.Option returns it)
    """An option of the actions, in its own panel of the help."""
    return typer.Option(*names, metavar=metavar, help=text, rich_help_panel=_OPTIONS_PANEL, show_default=False)


# NOTE[GX]: the same actions and options for both commands (27-dec-2026)
_List = Annotated[bool, _flag('--list', '-l', text="List the individuals in the file.")]
_Export = Annotated[str | None, _numbered('--export', '-e', text="Save an individual.")]
_ExportAll = Annotated[bool, _flag('--export-all', '-ea', text="Save all the individuals.")]
_ExportLgp = Annotated[str | None, _numbered('--export-lgp', '-el', text="Save the LGP image of an individual.")]
_ExportForest = Annotated[
    str | None, _numbered('--export-forest', '-ef', text="Save the forest image of an individual.")
]
_File = Annotated[Path | None, _setting('--file', '-f', metavar='FILE', text="File to read (default: the latest).")]
_Output = Annotated[
    str | None,
    _setting('--output', '-o', metavar='NAME', text="Output file, or its extension (default: individual-%d.txt)."),
]
_OutputDir = Annotated[Path, _setting('--output-dir', '-O', metavar='DIR', text="Output directory, created if needed.")]
_Force = Annotated[bool, _setting('--force', text="Overwrite existing files.")]

_NUM_HELP = "NUM is the id (i42, or just 42) or the number in the list (n1); %d in NAME is the id."


def _run_action(
    action: str | None,
    format_: str,
    number: str | None,
    file: Path | None,
    output: str | None,
    output_dir: Path,
    force: bool,
    reason: str | None = None,
) -> None:
    """Runs one of the actions of both commands, or lists the files."""
    match action:
        case None:
            list_files(format_)
        case 'list':
            list_individuals(file, format_)
        case 'export' | 'export_all':
            export(file, format_, number, output, output_dir, force, reason)
        case 'export_lgp' | 'export_forest':
            assert number is not None
            kind = action.removeprefix('export_')
            export_image(kind, number, file, format_, output, output_dir, force)


_CHECKPOINT_HELP = f"{_NUM_HELP}\n\nExamples: byron cp -l; byron cp -e n1 -o .py; byron cp -ea -O out"


@app.command('checkpoint', epilog=_CHECKPOINT_HELP)
@app.command('cp', epilog=_CHECKPOINT_HELP, hidden=True)
def checkpoint(
    ctx: typer.Context,
    do_list: _List = False,
    do_export: _Export = None,
    do_export_all: _ExportAll = False,
    do_export_lgp: _ExportLgp = None,
    do_export_forest: _ExportForest = None,
    do_operators: Annotated[bool, _flag('--operators', text="Show the statistics of the genetic operators.")] = False,
    do_picker: Annotated[bool, _flag('--picker', text="Show the status of the operator picker.")] = False,
    do_time: Annotated[bool, _flag('--time', text="Show the statistics of the evaluation times.")] = False,
    do_fitness: Annotated[bool, _flag('--fitness', text="Show the statistics of the fitness values.")] = False,
    file: _File = None,
    output: _Output = None,
    output_dir: _OutputDir = Path('.'),
    force: _Force = False,
) -> None:
    """Inspects checkpoints (alias: cp)."""
    statistics = {'operators': operators, 'picker': picker, 'time': time_, 'fitness': fitness}
    action = _action(ctx, {**_ACTIONS, **dict.fromkeys(statistics, ('file',))})
    if action in statistics:
        statistics[action](file)
        return
    number = do_export or do_export_lgp or do_export_forest
    _run_action(action, POPULATION_FORMAT, number, file, output, output_dir, force)


def slowest_problems(file: Path | None = None) -> None:
    """Shows the slowest individuals in a file, with the outliers in red."""
    path, data = _load(file, PROBLEMS_FORMAT)
    if not data['slowest']:
        _fail(f"No slowest individuals in {path}: expected a file saved with the option 'slowest' of ProblemLog")
    threshold = data['outlier_threshold']
    console = byron_logging._console
    console.print(
        f"[bold]{path}[/]: {data['outliers']} outliers in {len(data['times'])} evaluations"
        + (f", above {_format_seconds(threshold)}" if threshold is not None else " (too few, or too similar, times)"),
        highlight=False,
    )
    table = Table()
    for column in ('Rank', 'id', 'Time', 'Outlier', 'Fitness', 'Operator'):
        table.add_column(column, justify='left' if column in ('Fitness', 'Operator') else 'right')
    for rank, slow in enumerate(data['slowest'], start=1):
        individual = slow['individual']
        table.add_row(
            str(rank),
            str(individual['id']),
            _format_seconds(slow['seconds']),
            'yes' if slow['outlier'] else '',
            str(fitness_from_json(individual.get('fitness'))),
            _operator_name(individual),
            style='red' if slow['outlier'] else None,
        )
    console.print(table)


_PROBLEMS_HELP = f"{_NUM_HELP}\n\nExamples: byron p -l; byron p -e n1 -re; byron p -ea -rt -O out"


@app.command('problems', epilog=_PROBLEMS_HELP)
@app.command('p', epilog=_PROBLEMS_HELP, hidden=True)
def problems(
    ctx: typer.Context,
    do_list: _List = False,
    do_export: _Export = None,
    do_export_all: _ExportAll = False,
    do_export_lgp: _ExportLgp = None,
    do_export_forest: _ExportForest = None,
    do_slowest: Annotated[bool, _flag('--slowest', text="Show the slowest individuals, with the outliers.")] = False,
    file: _File = None,
    output: _Output = None,
    output_dir: _OutputDir = Path('.'),
    force: _Force = False,
    reason: Annotated[
        str | None,
        typer.Option(
            '--reason',
            '-r',
            metavar='HOW',
            callback=_reason,
            rich_help_panel=_OPTIONS_PANEL,
            help="Save the reason: txt, json, embed, none, or just t, j, e, n (default: show it).",
        ),
    ] = None,
) -> None:
    """Inspects individuals that caused problems (alias: p)."""
    with_reason = (*_OUTPUT, 'reason')
    action = _action(ctx, {**_ACTIONS, 'export': with_reason, 'export_all': with_reason, 'slowest': ('file',)})
    if action == 'slowest':
        slowest_problems(file)
        return
    number = do_export or do_export_lgp or do_export_forest
    _run_action(action, PROBLEMS_FORMAT, number, file, output, output_dir, force, reason)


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
