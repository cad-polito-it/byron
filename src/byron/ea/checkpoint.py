###################################|###|####################################
#   _____                          |   |                                   #
#  |  __ \--.--.----.-----.-----.  |===|  This file is part of Byron, an   #
#  |  __ <  |  |   _|  _  |     |  |___|  evolutionary source-code fuzzer. #
#  |____/ ___  |__| |_____|__|__|   ).(   Version 0.8a1 "Don Juan"         #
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
`byron.classes.jsonable`): the individuals, the grammar, and the state of the
run. The EAs save and load it through `Checkpointer`; `save_checkpoint` and
`load_checkpoint` do the same, with a couple of options. `save_individuals`
and `load_individuals` save and load only some individuals, without the state
of the run, in the same format.

By default, the EAs save a checkpoint at the end of each generation, in a new
file named by the global option `$checkpoint_file`,
`checkpoint_{generation}.json` (e.g. `checkpoint_7.json`), and delete the file
of the previous generation once the new one is saved, so that only the latest
is on disk. A run does not start if a checkpoint already exists: pass `resume`
to resume it, or remove the file to start over.
"""

__all__ = ['Checkpointer', 'load_checkpoint', 'load_individuals', 'save_checkpoint', 'save_individuals']

import re
from collections.abc import Sequence
from pathlib import Path

from byron.classes.individual import Individual
from byron.classes.population import Population
from byron.global_symbols import DEFAULT_OPTIONS
from byron.user_messages import *
from byron.user_messages import logger as byron_logger

DEFAULT_CHECKPOINT_FILE = 'checkpoint_{generation}.json'


def _template(filename: str | Path | None) -> str:
    """The name of a checkpoint, the global option if None."""
    if filename is None:
        return str(DEFAULT_OPTIONS.get('$checkpoint_file') or DEFAULT_CHECKPOINT_FILE)
    return str(filename)


def _numbered(template: str, generation: int) -> Path:
    """The name of the checkpoint of a generation."""
    return Path(template.replace('{generation}', str(generation)))


def _strip_phenotypes(data: dict) -> None:
    """Removes the phenotype of each individual from serialized data."""
    data['individuals'] = [{k: v for k, v in i.items() if k != 'phenotype'} for i in data['individuals']]


def save_checkpoint(population: Population, filename: str | Path | None = None, *, phenotypes: bool = True) -> None:
    """Saves the status of a population, and of its run, under a given name.

    Parameters
    ----------
    population : Population
        The population to save.
    filename : str or Path or None
        The name of the file, compressed if it ends with `.gz`; `{generation}`
        in it is replaced by the generation of the population. If None, the
        global option `$checkpoint_file`, or `checkpoint_{generation}.json`
        when that is None.
    phenotypes : bool
        Whether to save the phenotype of each individual too, for the reader.

    Raises
    ------
    SerializationError
        If part of the population cannot be serialized.
    """
    filename = _numbered(_template(filename), population.generation)
    if phenotypes:
        population.save_json(filename)
    else:
        data = population.to_json()
        _strip_phenotypes(data)
        population.save_status(filename, data)
    byron_logger.info(
        "Checkpoint: Saved population (gen %s, %s individuals) to %s", population.generation, len(population), filename
    )


def load_checkpoint(filename: str | Path | None, top_frame: type, *, restore_state: bool = True) -> Population:
    """Loads the status of a population, to resume its run.

    The grammar must be built again, by the same code, before loading; see
    `Population.from_json` for what happens if it differs.

    Parameters
    ----------
    filename : str or Path or None
        The name of the file. If it contains `{generation}`, the existing file
        with the highest generation. If None, the latest checkpoint named by
        the global option `$checkpoint_file`, or `checkpoint_{generation}.json`
        when that is None.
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
        If there is no checkpoint with a numbered name.
    SerializationError
        If the file does not hold a serialized population.
    """
    template = _template(filename)
    filename = Checkpointer(template, 'Checkpoint').latest if '{generation}' in template else Path(template)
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
    byron_logger.info(
        "Checkpoint: Loaded population (gen %s, %s individuals) from %s",
        population.generation,
        len(population),
        filename,
    )
    return population


def save_individuals(
    population: Population,
    filename: str | Path,
    *,
    indices: Sequence[int] | None = None,
    top_n: int | None = None,
    phenotypes: bool = True,
) -> None:
    """Saves some individuals of a population, without the state of the run.

    The file has the format of a checkpoint, with the grammar, the generation
    and the extra parameters of the population, but neither the random
    generator, nor the statistics of the operators, nor `ea_state`: it can be
    read with `load_individuals`, or with `load_checkpoint`, but a run cannot
    be resumed from it. The parents of a saved individual that are not saved
    are not recorded.

    Parameters
    ----------
    population : Population
        The population holding the individuals.
    filename : str or Path
        The name of the file, compressed if it ends with `.gz`.
    indices : Sequence[int] or None
        The positions of the individuals to save, in this order; a repeated
        individual is saved once.
    top_n : int or None
        The number of individuals to save from the top of the population,
        the fittest when it is sorted, as the EAs return it. Ignored if
        `indices` is given.
    phenotypes : bool
        Whether to save the phenotype of each individual too, for the reader.

    Raises
    ------
    IndexError
        If an index is out of range.
    SerializationError
        If part of an individual cannot be serialized.
    """
    # Claude [15-dec-2026]: a subset of the population, as a JSON file
    if indices is not None:
        selected = [population[i] for i in indices]
    elif top_n is not None:
        selected = population.individuals[:top_n]
    else:
        selected = population.individuals
    data = population.to_json()
    by_id = {d['id']: d for d in data['individuals']}
    data['individuals'] = [by_id[i] for i in dict.fromkeys(i.id for i in selected)]
    data['ea_state'] = dict()
    data['state'] = {'counters': data['state']['counters']}
    if not phenotypes:
        _strip_phenotypes(data)
    population.save_status(filename, data)
    byron_logger.info(
        "Checkpoint: Saved %s of %s individuals (gen %s) to %s",
        len(data['individuals']),
        len(population),
        population.generation,
        filename,
    )


def load_individuals(filename: str | Path, top_frame: type) -> list[Individual]:
    """Loads the individuals of a file, leaving the state of the run alone.

    The file is one saved by `save_individuals`, or a checkpoint. The grammar
    must be built again, by the same code, before loading; individuals that
    cannot be rebuilt with it are dropped with a warning (see
    `Population.from_json`). The random generator and the statistics of the
    operators are never touched.

    Parameters
    ----------
    filename : str or Path
        The name of the file.
    top_frame : type
        The top frame of the current grammar.

    Returns
    -------
    list[Individual]
        The individuals, in the order they were saved, with their fitness,
        age and lineage.

    Raises
    ------
    SerializationError
        If the file does not hold serialized individuals.
    """
    return load_checkpoint(filename, top_frame, restore_state=False).individuals


class Checkpointer:
    """The checkpoint of a run: a file saved at each generation.

    The name may contain `{generation}`: then each checkpoint is a new file,
    and the previous one is deleted; otherwise, the file is replaced.

    Parameters
    ----------
    checkpoint_file : str or Path or bool or None
        The name of the file; True for the global option `$checkpoint_file`;
        None, False or '' for no checkpoints.
    ea : str
        The name of the EA, for the messages.
    """

    def __init__(self, checkpoint_file: str | Path | bool | None, ea: str) -> None:
        if checkpoint_file is True:
            checkpoint_file = DEFAULT_OPTIONS.get('$checkpoint_file')
        self._template = str(checkpoint_file) if checkpoint_file else None
        self._ea = ea
        self._previous: Path | None = None

    @property
    def latest(self) -> Path | None:
        """The latest checkpoint on disk, or None."""
        if self._template is None:
            return None
        if '{generation}' not in self._template:
            return Path(self._template) if Path(self._template).exists() else None
        # the file with the highest generation
        before, after = self._template.split('{generation}', 1)
        pattern = re.compile(re.escape(Path(before).name) + r'(\d+)' + re.escape(after) + '$')
        folder = Path(before).parent
        found = [(int(m[1]), f) for f in folder.glob(Path(before).name + '*') if (m := pattern.match(f.name))]
        return max(found)[1] if found else None

    def start(self, top_frame: type, population: Population | None, resume: bool | str | Path) -> Population | None:
        """Returns the population to start from, loading it to resume.

        Raises
        ------
        ByronError
            If a checkpoint exists and `resume` is False, or if there is no
            checkpoint to resume.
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
            byron_logger.info("%s: Resuming from checkpoint %s", self._ea, filename)
            population = Population(top_frame)
            population.load_json(filename)
            return population
        if self.latest is not None:
            raise ByronError(
                f"{self._ea}: Checkpoint {self.latest} already exists: expected no checkpoint"
                + " — pass 'resume=True' to resume that run, or remove the file to start over"
            )
        return population

    def save(self, population: Population) -> None:
        """Saves the checkpoint of this generation, deleting the previous one.

        A failure produces a warning, and the run goes on.
        """
        if self._template is None:
            return
        filename = _numbered(self._template, population.generation)
        try:
            population.save_json(filename)
            byron_logger.debug("%s: Checkpoint saved to %s", self._ea, filename)
        except Exception as problem:
            byron_logger.error("%s: Failed to save checkpoint: %s", self._ea, problem)
            runtime_warning(f"{self._ea}: Failed to save checkpoint: {problem} — the run continues without it")
            return
        if self._previous is not None and self._previous != filename:
            self._previous.unlink(missing_ok=True)
        self._previous = filename
