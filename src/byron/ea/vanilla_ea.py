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
# v1 / August 2023 / Squillero (GX)

__all__ = ["vanilla_ea"]

from collections.abc import Sequence
from datetime import timedelta
from pathlib import Path
from time import perf_counter_ns, process_time_ns

from byron.classes.evaluator import *
from byron.classes.fitness import FitnessABC
from byron.classes.frame import *
from byron.classes.population import Population
from byron.classes.selement import *
from byron.fitness import make_fitness
from byron.global_symbols import *
from byron.operators import *
from byron.randy import rrandom
from byron.sys import *
from byron.user_messages import *
from byron.user_messages import logger as byron_logger

from .checkpoint import Checkpointer
from .selection import *


def _elapsed(start, *, process: bool = False, steps: int = 0):
    data = list()
    end = [process_time_ns(), perf_counter_ns()][::-1]
    e = str(timedelta(microseconds=(end[0] - start[0]) // 1e3)) + '.0000000000'
    s = e[: e.index('.') + 3] + ' [t]'
    data.append('⌛ ' + s)
    if steps:
        e = str(timedelta(microseconds=(end[0] - start[0]) // 1e3 // steps)) + '.0000000000'
        s = e[: e.index('.') + 3]
        data.append('🏃 ' + s)
    if process:
        e = str(timedelta(microseconds=(end[1] - start[1]) // 1e3)) + '.0000000000'
        s = e[: e.index('.') + 3] + ' [byron]'
        data.append('🕙️  ' + s)
    return ' / '.join(data)


def _new_best(population: Population, evaluator: EvaluatorABC):
    byron_logger.info(
        "VanillaEA: 🍀 %s",
        population[0].describe(include_fitness=True, include_structure=False, include_age=True, include_lineage=False),
    )


def vanilla_ea(
    top_frame: type[FrameABC],
    evaluator: EvaluatorABC,
    mu: int = 10,
    lambda_: int = 20,
    max_generation: int = 100,
    max_fitness: FitnessABC | float | Sequence[float] | None = None,
    population_extra_parameters: dict | None = None,
    population: Population | None = None,
    checkpoint_file: str | Path | bool | None = True,
    resume: bool | str | Path = False,
    tournament_size: float = 2,
) -> Population:
    r"""A simple evolutionary algorithm

    Parameters
    ----------
    top_frame
        The top_frame of individuals
    evaluator
        The evaluator used to evaluate individuals
    mu
        The size of the population
    lambda_
        The size of the offspring
    population
        A population to evolve; if None, a new one is created
    checkpoint_file
        The checkpoint saved at each generation: True for the global option
        '$checkpoint_file' ('checkpoint_{generation}.json'); None, False or ''
        for none. If the name contains '{generation}', each checkpoint is a new
        file, and the previous one is deleted once it is saved. The run stops
        at once if the checkpoint already exists and `resume` is False.
    resume
        True to resume from the latest checkpoint, or the name of the
        checkpoint to resume from.
    tournament_size
        The number of contenders in the tournament that selects each parent;
        a fractional part is the probability of one more.

    Returns
    -------
    Population
        The last population

    """
    start = perf_counter_ns(), process_time_ns()
    byron_logger.info("VanillaEA: 🍦 [b]VanillaEA started[/] ┈ %s", _elapsed(start, process=True))

    SElement.is_valid = SElement._is_valid_debug

    # Claude [13-dec-2026]: a checkpoint at each generation, and resuming
    checkpoint = Checkpointer(checkpoint_file, 'VanillaEA')
    population = checkpoint.start(top_frame, population, resume)

    ops0 = [op for op in get_operators() if op.num_parents is None]
    assert ops0, f"{PARANOIA_VALUE_ERROR}: No initializers"
    ops = [op for op in get_operators() if op.num_parents is not None]
    assert ops, f"{PARANOIA_VALUE_ERROR}: No genetic operators"

    if population is None:
        population = Population(top_frame, extra_parameters=population_extra_parameters, memory=False)
        # Initialize population
        gen0 = list()
        while len(gen0) < mu:
            o = rrandom.choice(ops0)
            gen0 += o(top_frame=top_frame)

        population += gen0
        evaluator(population)
        population.sort()
        best = population[0]
        _new_best(population, evaluator)
        checkpoint.save(population)
    else:
        byron_logger.info("VanillaEA: Resuming from checkpoint at generation %s", population.generation)
        best = population[0]

    silent_pause = 1
    if notebook_mode:
        silent_pause = 5

    byron_logger.info("VanillaEA: End of initialization ┈ %s", _elapsed(start, steps=evaluator.fitness_calls))

    stopping_conditions = list()
    stopping_conditions.append(lambda: population.generation >= max_generation)
    if max_fitness is not None:
        if not isinstance(max_fitness, FitnessABC):
            max_fitness = make_fitness(max_fitness)
        stopping_conditions.append(lambda: best.fitness == max_fitness or best.fitness >> max_fitness)

    # Let's roll
    while not any(s() for s in stopping_conditions):
        new_individuals = list()
        for step in range(lambda_):
            op = rrandom.choice(ops)
            parents = list()
            for _ in range(op.num_parents):
                # Claude [15-dec-2026]: fix, size 1 was a random pick
                parent = tournament_selection(population, tournament_size)
                parents.append(parent)
            new_individuals += op(*parents)

        if not new_individuals:
            byron_logger.warning(
                "VanillaEA: empty offspring (no new individuals) ┈ %s", _elapsed(start, steps=evaluator.fitness_calls)
            )
        population += new_individuals

        old_best = best
        evaluator(population)
        # population.freeze_individual()
        population.sort()
        population.individuals[mu:] = []
        best = population[0]
        # ic(best.fitness, f"{best.fitness}", old_best.fitness, f"{old_best.fitness}")
        if best.fitness >> old_best.fitness:
            _new_best(population, evaluator)
        checkpoint.save(population)

        byron_logger.hesitant_log(
            silent_pause,
            LOGGING_INFO,
            "VanillaEA: End of generation %s (𝐻: %.4f) ┈ %s",
            population.generation,
            population.entropy,
            _elapsed(start, steps=evaluator.fitness_calls),
        )

    byron_logger.info("VanillaEA: 🍦 [b]VanillaEA completed[/] ┈ %s", _elapsed(start, process=True))
    byron_logger.info(
        "VanillaEA: 🏆 %s",
        population[0].describe(include_fitness=True, include_structure=False, include_age=True, include_lineage=True),
    )

    return population
