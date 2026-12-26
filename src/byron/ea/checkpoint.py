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

"""Checkpoints: saving the status of a run, and loading it to resume.

A checkpoint is a `Population` saved with `save_json` (see
`byron.classes.jsonable`), and always the whole state of a run: the grammar
(from the top frame), the individuals with their phenotypes,
the global and extra parameters, and the state of the run. The EAs save and
load it through `Checkpointer`; `save_checkpoint` and `load_checkpoint` do the
same, by hand.

By default, the EAs save a checkpoint at the end of each generation, in a new
file named by the global option `$checkpoint_file`,
`checkpoint_{generation}.json` (e.g. `checkpoint_7.json`), and delete the file
of the previous generation once the new one is saved, so that only the latest
is on disk. A run starts by deleting the existing checkpoints of its name,
unless `resume` asks to resume from one.

The name of a checkpoint is a `str.format` template, filled with the symbols
of `CHECKPOINT_SYMBOLS` when the file is saved: `generation`, the generation
of the population; `size`, its number of individuals; `now`, the current
`datetime`, for any format, e.g. `{now:%Y%m%d}`; `date`, `time` and
`datetime`, the same as `2026-12-16`, `13-05-59` and `2026-12-16_13-05-59`;
`timestamp`, the Unix time in seconds; `pid`, the process; `host`, the
computer; `version`, Byron's.
Format specifications work as usual, e.g. `{generation:04d}`, and `{{` and
`}}` stand for literal braces.
"""

# NOTE[GX]: Required for Python 3.13 compatibility (26-dec-2026)
from __future__ import annotations

__all__ = ['CHECKPOINT_SYMBOLS', 'Checkpointer', 'load_checkpoint', 'save_checkpoint']

import glob
import os
import platform
import re
from datetime import datetime
from pathlib import Path
from string import Formatter

from byron import logging as byron_logging
from byron.classes.population import Population
from byron.global_symbols import DEFAULT_OPTIONS, PARANOIA_SYSTEM_ERROR, PARANOIA_VALUE_ERROR, __version__
from byron.user_messages import ByronError, runtime_warning

DEFAULT_CHECKPOINT_FILE = 'checkpoint_{generation}.json'

# the symbols of the name of a checkpoint, see `_symbols`
CHECKPOINT_SYMBOLS = ('generation', 'size', 'now', 'date', 'time', 'datetime', 'timestamp', 'pid', 'host', 'version')


def _template(filename: str | Path | None) -> str:
    """The name of a checkpoint, the global option if None, once checked."""
    template = str(DEFAULT_OPTIONS.get('$checkpoint_file') or DEFAULT_CHECKPOINT_FILE if filename is None else filename)
    _check_template(template)
    return template


def _symbol(field: str) -> str:
    """The symbol of a replacement field, e.g. 'now' for 'now.year'."""
    return re.split(r'[.\[]', field, maxsplit=1)[0]


def _fields(template: str) -> list[str]:
    """The names of the symbols in the name of a checkpoint, in order."""
    return [_symbol(f) for _, f, _, _ in Formatter().parse(template) if f is not None]


def _check_template(template: str) -> None:
    """Checks that the name of a checkpoint is a template of known symbols.

    Raises
    ------
    ByronError
        If the template is malformed or names an unknown symbol.
    """
    try:
        unknown = [f for f in _fields(template) if f not in CHECKPOINT_SYMBOLS]
    except ValueError as problem:
        raise ByronError(
            f"Checkpoint: Malformed name {template!r}: {problem} — write '{{{{' and '}}}}' for literal braces"
        ) from None
    if unknown:
        raise ByronError(
            f"Checkpoint: Unknown symbol {{{unknown[0]}}} in the name {template!r}: expected one of "
            + ', '.join(CHECKPOINT_SYMBOLS)
            + " — write '{{' and '}}' for literal braces"
        )


def _symbols(population: Population) -> dict[str, object]:
    """The values of the symbols of a checkpoint name, for a population."""
    now = datetime.now()
    symbols = {
        'generation': population.generation,
        'size': len(population),
        'now': now,
        'date': now.strftime('%Y-%m-%d'),
        'time': now.strftime('%H-%M-%S'),
        'datetime': now.strftime('%Y-%m-%d_%H-%M-%S'),
        'timestamp': int(now.timestamp()),
        'pid': os.getpid(),
        'host': platform.node(),
        'version': __version__,
    }
    assert tuple(symbols) == CHECKPOINT_SYMBOLS, f"{PARANOIA_SYSTEM_ERROR}: Symbols out of sync with CHECKPOINT_SYMBOLS"
    return symbols


def _numbered(template: str, population: Population) -> Path:
    """The name of the checkpoint of a population, its symbols filled in."""
    # NOTE[GX]: str.format with all the symbols, not only {generation}
    # (16-dec-2026)
    return Path(template.format_map(_symbols(population)))


def _patterns(template: str) -> tuple[str, re.Pattern]:
    """The glob pattern and the regular expression of the files of a name.

    Each symbol matches anything, except the first `{generation}`, which
    matches its digits, possibly with separators, e.g. `{generation:,}`.
    """
    pattern, regex = '', ''
    for literal, field, _, _ in Formatter().parse(template):
        pattern += glob.escape(literal)
        regex += re.escape(literal)
        if field is None:
            continue
        pattern += '*'
        if _symbol(field) == 'generation' and '(?P<generation>' not in regex:
            regex += r'\s*(?P<generation>\d[\d,_]*)'
        else:
            regex += '.*?'
    return pattern, re.compile(regex)


def save_checkpoint(population: Population, filename: str | Path | None = None) -> None:
    """Saves the status of a population, and of its run, under a given name.

    Parameters
    ----------
    population : Population
        The population to save.
    filename : str or Path or None
        The name of the file, compressed if it ends with `.gz`: a template
        filled with the symbols of `CHECKPOINT_SYMBOLS`, such as
        `{generation}`. If None, the global option `$checkpoint_file`, or
        `checkpoint_{generation}.json` when that is None.

    Raises
    ------
    ByronError
        If the name is malformed or names an unknown symbol.
    SerializationError
        If part of the population cannot be serialized.
    """
    # NOTE[GX]: a checkpoint is always complete, with the phenotypes: the
    # option to leave them out is gone (20-dec-2026)
    filename = _numbered(_template(filename), population)
    population.save_json(filename)
    byron_logging.info(
        "Checkpoint: Saved population (gen %s, %s individuals) to %s", population.generation, len(population), filename
    )


def load_checkpoint(filename: str | Path | None, top_frame: type, *, restore_state: bool = True) -> Population:
    """Loads the status of a population, to resume its run.

    The grammar must be built again, by the same code, before loading; see
    `Population.from_json` for what happens if it differs.

    Parameters
    ----------
    filename : str or Path or None
        The name of the file. If it contains symbols, such as `{generation}`,
        the latest existing file it matches, see `Checkpointer.latest`. If
        None, the latest checkpoint named by the global option
        `$checkpoint_file`, or `checkpoint_{generation}.json` when that is
        None.
    top_frame : type
        The top frame of the current grammar.
    restore_state : bool
        Whether to restore the random generator and the statistics of the
        operators, so that a resumed run goes on as the original one.

    Returns
    -------
    Population
        The population, with its generation and `ea_state`.

    Raises
    ------
    ByronError
        If the name is malformed or names an unknown symbol, or if there is
        no checkpoint matching a name with symbols.
    SerializationError
        If the file does not hold a serialized population.
    """
    template = _template(filename)
    filename = Checkpointer(template, 'Checkpoint').latest if _fields(template) else Path(template)
    if filename is None:
        raise ByronError(f"Checkpoint: No checkpoint to load: expected a file named {template}")
    population = Population(top_frame)
    if restore_state:
        population.load_json(filename)
    else:
        data = Population.load_status(filename)
        if isinstance(data, dict):
            data['state'] = {'counters': (data.get('state') or dict()).get('counters', dict())}
        population.from_json(data)
    byron_logging.info(
        "Checkpoint: Loaded population (gen %s, %s individuals) from %s",
        population.generation,
        len(population),
        filename,
    )
    return population


class Checkpointer:
    """The checkpoint of a run: a file saved at each generation.

    The name is a template filled with the symbols of `CHECKPOINT_SYMBOLS`,
    such as `{generation}`: when the name of a checkpoint differs from the
    previous one, the previous file is deleted once the new one is saved;
    otherwise, the file is replaced.

    Parameters
    ----------
    checkpoint_file : str or Path or bool or None
        The name of the file; True for the global option `$checkpoint_file`;
        None, False or '' for no checkpoints.
    ea : str
        The name of the EA, for the messages.

    Raises
    ------
    ByronError
        If the name is malformed or names an unknown symbol.
    """

    def __init__(self, checkpoint_file: str | Path | bool | None, ea: str) -> None:
        if checkpoint_file is True:
            checkpoint_file = DEFAULT_OPTIONS.get('$checkpoint_file')
        self._template = str(checkpoint_file) if checkpoint_file else None
        if self._template is not None:
            _check_template(self._template)
        self._ea = ea
        self._previous: Path | None = None

    def _existing(self) -> list[tuple[int, float, str]]:
        """The checkpoints on disk: (generation, mtime, name) for each.

        The generation is -1 if the name has no `{generation}`.
        """
        if self._template is None:
            return list()
        if not _fields(self._template):
            path = Path(self._template.format())  # '{{' and '}}' are braces
            return [(-1, path.stat().st_mtime, str(path))] if path.exists() else list()
        # NOTE[GX]: match any symbol, not only {generation} (16-dec-2026)
        pattern, regex = _patterns(self._template)
        found = list()
        for name in glob.glob(pattern):
            if match := regex.fullmatch(name):
                digits = match.groupdict().get('generation')
                generation = int(re.sub(r'\D', '', digits)) if digits else -1
                found.append((generation, os.path.getmtime(name), name))
        return found

    @property
    def latest(self) -> Path | None:
        """The latest checkpoint on disk, or None.

        With symbols in the name, the existing file it matches with the
        highest generation, if the name has `{generation}`, and then the most
        recently modified.
        """
        found = self._existing()
        return Path(max(found)[2]) if found else None

    def start(self, top_frame: type, population: Population | None, resume: bool | str | Path) -> Population | None:
        """Returns the population to start from, loading it to resume.

        Unless resuming, it deletes the existing checkpoints of the name.

        Raises
        ------
        ByronError
            If there is no checkpoint to resume.
        """
        if resume:
            assert population is None, f"{PARANOIA_VALUE_ERROR}: Can't both resume and start from a population"
            filename = self.latest if resume is True else Path(resume)
            if filename is None or not filename.exists():
                raise ByronError(
                    f"{self._ea}: No checkpoint to resume: expected {filename or self._template}"
                    + " — run without 'resume' to start over"
                )
            self._previous = filename
            byron_logging.info("%s: Resuming from checkpoint %s", self._ea, filename)
            population = Population(top_frame)
            population.load_json(filename)
            return population
        # NOTE[GX]: a new run deletes the old checkpoints, instead of refusing
        # to start (20-dec-2026)
        for _, _, name in sorted(self._existing()):
            byron_logging.info("%s: Removing old checkpoint %s", self._ea, name)
            Path(name).unlink(missing_ok=True)
        return population

    def save(self, population: Population) -> None:
        """Saves the checkpoint of this generation, deleting the previous one.

        A failure produces a warning, and the run goes on.
        """
        if self._template is None:
            return
        filename = _numbered(self._template, population)
        try:
            population.save_json(filename)
            byron_logging.debug("%s: Checkpoint saved to %s", self._ea, filename)
        except Exception as problem:
            byron_logging.error("%s: Failed to save checkpoint: %s", self._ea, problem)
            runtime_warning(f"{self._ea}: Failed to save checkpoint: {problem} — the run continues without it")
            return
        if self._previous is not None and self._previous != filename:
            self._previous.unlink(missing_ok=True)
        self._previous = filename
