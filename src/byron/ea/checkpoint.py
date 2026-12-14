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

A checkpoint is a `Population` saved with `save_json` (see `byron.classes.jsonable`):
the individuals, the grammar, and the state of the run. The EAs save and load
it through `Checkpointer`; `save_checkpoint` and `load_checkpoint` do the
same, with a couple of options.

By default, the EAs save a checkpoint at each generation, replacing the
previous one, in the file named by the global option `$checkpoint_file`
(`byron-status.json`). A run does not start if the checkpoint already exists:
pass `resume` to resume it, or remove the file to start over.
"""

__all__ = ['Checkpointer', 'load_checkpoint', 'save_checkpoint']

import re
from pathlib import Path

from byron.classes.population import Population
from byron.global_symbols import DEFAULT_OPTIONS
from byron.user_messages import *
from byron.user_messages import logger as byron_logger


def save_checkpoint(population: Population, filename: str | Path | None = None, *, phenotypes: bool = True) -> None:
    """Saves the status of a population, and of its run, under a given name.

    Parameters
    ----------
    population : Population
        The population to save.
    filename : str or Path or None
        The name of the file, compressed if it ends with `.gz`;
        `Population.DEFAULT_FILENAME` if None.
    phenotypes : bool
        Whether to save the phenotype of each individual too, for the reader.

    Raises
    ------
    SerializationError
        If part of the population cannot be serialized.
    """
    filename = population.DEFAULT_FILENAME if filename is None else filename
    if phenotypes:
        population.save_json(filename)
    else:
        data = population.to_json()
        data['individuals'] = [{k: v for k, v in i.items() if k != 'phenotype'} for i in data['individuals']]
        population.save_status(filename, data)
    byron_logger.info(
        "Checkpoint: Saved population (gen %s, %s individuals) to %s", population.generation, len(population), filename
    )


def load_checkpoint(filename: str | Path | None, top_frame: type, *, restore_state: bool = True) -> Population:
    """Loads the status of a population, to resume its run.

    The grammar must be built again, by the same code, before loading; see
    `Population.deserialize` for what happens if it differs.

    Parameters
    ----------
    filename : str or Path or None
        The name of the file; `Population.DEFAULT_FILENAME` if None.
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
    SerializationError
        If the file does not hold a serialized population.
    """
    filename = Population.DEFAULT_FILENAME if filename is None else filename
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


class Checkpointer:
    """The checkpoint of a run: a file saved at each generation.

    The name may contain `{generation}`: then each checkpoint is a new file,
    and the previous one is deleted; otherwise, the file is replaced.

    Parameters
    ----------
    checkpoint_file : str or Path or bool or None
        The name of the file; True for the global option `$checkpoint_file`;
        None or False for no checkpoints.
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
        filename = Path(self._template.format(generation=population.generation))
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
