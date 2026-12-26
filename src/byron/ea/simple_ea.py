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
# v1 / August 2023 / Sacchet (MS)
# v2 / January 2026 / Franout (FA)
# v3 / December 2026 / Claude Code (CC)

# NOTE[GX]: Required for Python 3.13 compatibility (26-dec-2026)
from __future__ import annotations

__all__ = ['simple_ea']


from collections import Counter
from collections.abc import Callable, Sequence
from datetime import timedelta
from inspect import signature
from pathlib import Path
from time import perf_counter_ns, process_time_ns

import byron.classes.frame  # noqa: F401
import byron.operators  # noqa: F401
from byron import logging as byron_logging
from byron.classes.evaluator import EvaluatorABC
from byron.classes.fitness import FitnessABC
from byron.classes.macro import Macro
from byron.classes.population import Population
from byron.fitness import fitness_like
from byron.global_symbols import LOGGING_INFO, PARANOIA_TYPE_ERROR, notebook_mode
from byron.grammar.frame import FrameLike, as_frame
from byron.randy import rrandom
from byron.registry import Statistics
from byron.status import get_operators
from byron.user_messages import ByronError, syntax_warning_hint

from .checkpoint import Checkpointer
from .operator_picker import OperatorPicker
from .parameter_picker import ParameterPicker
from .selection import tournament_selection

# How many aborts of the initializers in a row make simple_ea give up
MAX_ATTEMPTS = 10_000


def _elapsed(start: Sequence[int], *, process: bool = False, steps: int = 0) -> str:
    """Formats the time elapsed since `start` (and the steps per second)."""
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
        data.append('🕙  ' + s)
    return ' / '.join(data)


def _new_best(population: Population, evaluator: EvaluatorABC) -> None:
    """Logs the best individual found."""
    if not byron_logging.is_enabled_for(byron_logging.INFO):
        return
    byron_logging.info(
        "SimpleEA: 🍀 %s [🕓 G: %s  f(): %s]",
        population[0].describe(include_fitness=True, include_structure=False, include_age=True, include_lineage=False),
        f'{population.generation:,}',
        f'{evaluator.fitness_calls:,}',
    )


def simple_ea(
    top_frame: FrameLike,
    evaluator: EvaluatorABC,
    max_fitness: FitnessABC | float | Sequence[float] | None = None,
    num_heroes: int = 0,
    lifespan: int | None = None,
    operators: list[Callable] | None = None,
    operator_picker_init: dict | None = None,
    parameters: dict | None = None,
    population_extra_parameters: dict | None = None,
    population: Population | None = None,
    stopper: Callable | None = None,
    checkpoint_file: str | Path | bool | None = True,
    resume: bool | str | Path = False,
    checkpoint_callback: Callable[[Population, int], None] | None = None,
) -> Population:
    r"""A configurable self-adaptive evolutionary algorithm

    Parameters
    ----------
    top_frame
        The top_frame of individuals; anything `as_frame` casts to a frame
        (a macro or a string, with a hint)
    evaluator
        The evaluator used to evaluate individuals
    max_fitness
        The fitness that stops the run when the best individual reaches or
        dominates it; a number or a sequence is converted, after the first
        evaluation, to the type of the fitness values (`fitness_like`), and
        a fitness must already be of that type. For a reversed (minimized)
        fitness, give the plain value to reach, e.g. ``0`` for no errors
    num_heroes
        The number of best individuals spared by aging, see `lifespan`
    lifespan
        The number of generations an individual survives
    operators
        Which operators you want to use
    operator_picker_init
        The keyword arguments of the `OperatorPicker` that picks the
        operators, e.g. ``{'utilities': (0.0, 0.5, 1.0), 'gamma': 0.98}``
    parameters
        The keyword arguments of the `ParameterPicker` that gives `mu` (the
        size of the population, 10), `lambda_` (the operator calls of each
        generation that create something, 20; the operators that abort are
        redrawn, and the picker is told how many calls, aborts and successes
        it took), `strength` (0.5 at first, then adapted with the 1/5 success
        rule) and `tournament_size` (the number of contenders in the
        tournament that selects each parent, 2; a fractional part is the
        probability of one more), e.g.
        ``{'mu': 30, 'lambda_': 20}``, where ``'μ'``, ``'λ'`` and
        ``'lambda'`` are valid aliases of ``'mu'`` and ``'lambda_'``; when resuming, they replace
        the saved values
    population_extra_parameters
        Extra parameters for the population; when resuming, or starting from
        `population`, they replace those of the population
    population
        Pre-initialized Population object to evolve. If None, creates a new
        population.
    stopper
        Custom stopping condition function
    checkpoint_file
        The checkpoint saved at each generation: True (the default) for the
        global option '$checkpoint_file' ('checkpoint_{generation}.json');
        None, False or '' for none; or a name, a `str.format` template of the
        symbols of `byron.ea.CHECKPOINT_SYMBOLS`, such as '{generation}' or
        '{date}'. When the name changes, each checkpoint is a new file, and
        the previous one is deleted once it is saved. Unless `resume` is
        given, a run starts by deleting the existing checkpoints of its name.
    resume
        True to resume from the latest checkpoint, or the name of the
        checkpoint to resume from.
    checkpoint_callback
        Custom callback function(population, generation) called after each
        generation.

    Returns
    -------
    Population
        The last population

    Examples
    --------
    >>> # A checkpoint at each generation, in 'run_gen7.json', 'run_gen8.json',
    >>> # ...
    >>> population = simple_ea(
    ...     top_frame, evaluator,
    ...     parameters={'max_generation': 100},
    ...     checkpoint_file='run_gen{generation}.json'
    ... )

    >>> # Custom callback for user-controlled checkpointing
    >>> def my_callback(pop, gen):
    ...     if gen % 20 == 0:
    ...         save_checkpoint(pop, f'milestone_{gen}.json')
    >>> population = simple_ea(
    ...     top_frame, evaluator, checkpoint_callback=my_callback
    ... )

    >>> # Resume from the latest checkpoint, up to generation 100
    >>> population = simple_ea(
    ...     top_frame, evaluator, parameters={'max_generation': 100},
    ...     resume=True
    ... )
    """

    # NOTE[GX]: the top frame may be a macro or a string, used as a sequence
    # of one macro, with a hint (20-dec-2026)
    if isinstance(top_frame, str) or (isinstance(top_frame, type) and issubclass(top_frame, Macro)):
        assert syntax_warning_hint(
            "top_frame is a macro: expected a frame — it is used as a sequence of one macro",
            stacklevel_offset=1,
        )
    top_frame = as_frame(top_frame)

    start = perf_counter_ns(), process_time_ns()
    silent_pause = 1
    if notebook_mode:
        silent_pause = 5
    byron_logging.info("SimpleEA: 🧬 [b]SimpleEA started[/] ┈ %s", _elapsed(start, process=True))
    byron_logging.info("SimpleEA: runs in different processes may differ, even with the same seed")

    # NOTE[GX]: a checkpoint at each generation, and resuming (13-dec-2026)
    checkpoint = Checkpointer(checkpoint_file, 'SimpleEA')
    population = checkpoint.start(top_frame, population, resume)

    def _end_generation(pop: Population, calls: int = 0, aborts: int = 0, successes: int = 0) -> None:
        """Updates the pickers, then saves the checkpoint, with their state."""
        operator_picker.update()
        parameter_picker.update(pop, calls=calls, aborts=aborts, successes=successes)
        pop.ea_state['operator_picker'] = operator_picker.to_json()
        pop.ea_state['operator_picker_init'] = OperatorPicker.init_to_json(operator_picker_init)
        pop.ea_state['parameter_picker'] = parameter_picker.to_json()
        # NOTE[GX]: the statistics of the evaluator, for the command line
        # (23-dec-2026)
        pop.ea_state['evaluator_stats'] = evaluator.stats_to_json()
        checkpoint.save(pop)

    # initialize population or resume from checkpoint
    if population is None:
        population = Population(top_frame, extra_parameters=population_extra_parameters, memory=False)
        is_resuming = False
    else:
        is_resuming = True
        byron_logging.info("SimpleEA: Resuming from checkpoint at generation %s", population.generation)
        if population_extra_parameters:
            population.update_extra_parameters(population_extra_parameters)

    if not operators:
        operators = get_operators()
    if not is_resuming:
        # NOTE[GX]: fix, the operators were reset in the order of a set of
        # functions, which hash by address; the order is now the one given
        # (18-dec-2026)
        for op in dict.fromkeys([*get_operators(), *operators]):
            op.stats = Statistics()

    # stopping conditions
    stopping_conditions = list()
    if stopper:
        stopping_conditions.append(lambda: stopper(population))
    # (the limit is a parameter of the picker, created below)
    stopping_conditions.append(
        lambda: parameter_picker.max_generation is not None and population.generation >= parameter_picker.max_generation
    )
    if max_fitness is not None:
        stopping_conditions.append(lambda: best.fitness == max_fitness or best.fitness >> max_fitness)

    def _set_target(sample: FitnessABC) -> None:
        """Makes max_fitness of the type of the fitness values (see M2)."""
        nonlocal max_fitness
        if max_fitness is None:
            return
        if isinstance(max_fitness, FitnessABC):
            assert type(max_fitness) is type(sample), (
                f"{PARANOIA_TYPE_ERROR}: max_fitness {max_fitness!r} is a {type(max_fitness).__name__}"
                + f": expected a {type(sample).__name__}, the type of the fitness values"
                + " — give a plain value to have it converted"
            )
        else:
            value = max_fitness
            max_fitness = fitness_like(value, sample)
            byron_logging.info(
                "SimpleEA: max_fitness %r is %s, of the type of the fitness values",
                value,
                max_fitness,
            )

    population.operators_gen0 = [op for op in operators if op.num_parents is None]
    population.operators = [op for op in operators if op.num_parents is not None]
    # NOTE[GX]: the Estimator is replaced by two pickers, one for the
    # operators (a dynamic outcome bandit) and one for the parameters, set
    # through their init dictionaries; a checkpoint of the Estimator gives
    # fresh pickers (21-dec-2026)
    # NOTE[GX]: the arguments of the operator picker are saved with the
    # population, so that its table can be shown later; when resuming, those
    # given to the call replace the saved ones (22-dec-2026)
    if is_resuming:
        saved_init = OperatorPicker.init_from_json(
            population.operators, population.ea_state.get('operator_picker_init', dict())
        )
        operator_picker_init = saved_init | (operator_picker_init or dict())
    operator_picker = OperatorPicker(population.operators, **(operator_picker_init or {}))
    # NOTE[GX]: `μ` and `λ` are aliases of `mu` and `lambda_` (22-dec-2026)
    # NOTE[GX]: `max_generation` is only a constant parameter of the picker,
    # no longer an argument of the call; it defaults to 100 (23-dec-2026)
    parameters = ParameterPicker.canonical(parameters or {})
    parameter_picker = ParameterPicker(**parameters)
    if is_resuming:
        population.ea_state.pop('estimator', None)
        if 'operator_picker' in population.ea_state:
            operator_picker.from_json(population.ea_state['operator_picker'])
        # the values given to the call replace the saved ones, see L34
        parameter_picker.from_json(population.ea_state.get('parameter_picker', {}) | parameters)
        # the evaluator goes on from the saved statistics, unless it has its own
        if 'evaluator_stats' in population.ea_state and not evaluator._eval_times:
            evaluator.stats_from_json(population.ea_state['evaluator_stats'])

    # NOTE[GX]: a progress bar of the generations, at level INFO; without
    # max_generation it pulses (16-dec-2026)
    # NOTE[GX]: the bar starts before generation 0, which may take long, so
    # that it shows at once; a new population is at generation -1 until then
    # (20-dec-2026)
    with byron_logging.start_progress(
        "SimpleEA: Generations", total=parameter_picker.max_generation, completed=max(population.generation, 0)
    ):
        # Only initialize population if not resuming from checkpoint
        if not is_resuming:
            gen0 = list()
            failures = 0
            reasons = Counter()
            while len(gen0) < parameter_picker.mu:
                o = rrandom.choice(population.operators_gen0)
                before = Counter(o.abort_reasons)
                new = o(top_frame=top_frame)
                if new:
                    failures, reasons = 0, Counter()
                else:
                    failures += 1
                    reasons += o.abort_reasons - before
                if failures >= MAX_ATTEMPTS:
                    reason, count = reasons.most_common(1)[0] if reasons else ("unknown", failures)
                    raise ByronError(
                        f"SimpleEA: the initializers gave no valid individual in {MAX_ATTEMPTS:,} calls in a row:"
                        + " expected a grammar that can produce one"
                        + f" — the most frequent reason, in {count:,} calls, was: {reason}"
                        + " (check the recursion and the `depth_limit` of the frames,"
                        + " and checks such as `max_instances`)"
                    )
                gen0 += new
            population += gen0
            evaluator(population)
            population.sort()
            best = population[0]
            _set_target(best.fitness)
            _new_best(population, evaluator)

            _end_generation(population)

            # Custom callback
            if checkpoint_callback:
                try:
                    checkpoint_callback(population, population.generation)
                except Exception as e:
                    byron_logging.error("SimpleEA: Checkpoint callback error: %s", e)
        else:
            # When resuming, best is already in population[0] after loading
            best = population[0]
            _set_target(best.fitness)
            byron_logging.info("SimpleEA: Resumed with best fitness: %s", best.fitness)

        # begin evolution!
        while not any(s() for s in stopping_conditions):
            new_individuals = list()
            strength = parameter_picker.strength
            lambda_ = parameter_picker.lambda_
            calls, aborts, failures = 0, 0, 0
            # NOTE[GX]: the successes are counted by the operators when the
            # offspring are evaluated; the generation's are the difference
            # (22-dec-2026)
            successes_before = sum(op.stats.successes for op in operator_picker.operators)
            reasons = Counter()
            # NOTE[GX]: lambda_ is the number of operator calls that worked,
            # i.e., that created something, however many individuals: a call
            # that aborts is counted for the parameter picker and redrawn,
            # so that a generation is never empty (22-dec-2026)
            while calls - aborts < lambda_:
                op = operator_picker.pick()
                parents = list()
                for _ in range(op.num_parents):
                    parents.append(tournament_selection(population, parameter_picker.tournament_size))
                before = Counter(op.abort_reasons)
                if 'strength' in signature(op).parameters:
                    new = op(*parents, strength=strength)
                else:
                    new = op(*parents)
                calls += 1
                if new:
                    new_individuals += new
                    failures, reasons = 0, Counter()
                    continue
                aborts += 1
                failures += 1
                reasons += op.abort_reasons - before
                if failures >= MAX_ATTEMPTS:
                    reason, count = reasons.most_common(1)[0] if reasons else ("unknown", failures)
                    raise ByronError(
                        f"SimpleEA: the operators gave no offspring in {MAX_ATTEMPTS:,} calls in a row:"
                        + " expected a genome that some operator can change"
                        + f" — the most frequent reason, in {count:,} calls, was: {reason}"
                    )

            if lifespan is not None:
                population.life_cycle(lifespan, 1, num_heroes)
            population += new_individuals

            evaluator(population)
            population.sort()

            population.individuals[parameter_picker.mu :] = []

            if best.fitness << population[0].fitness:
                best = population[0]
                _new_best(population, evaluator)

            successes = sum(op.stats.successes for op in operator_picker.operators) - successes_before
            _end_generation(population, calls, aborts, successes)

            # Custom callback
            if checkpoint_callback:
                try:
                    checkpoint_callback(population, population.generation)
                except Exception as e:
                    byron_logging.error("SimpleEA: Checkpoint callback error: %s", e)

            byron_logging.progress(completed=population.generation)
            byron_logging.hesitant_log(
                silent_pause,
                LOGGING_INFO,
                "SimpleEA: Gen: %s (𝐻: %.4f, σ: %.3f) ┈ %s",
                population.generation,
                population.entropy,
                strength,
                _elapsed(start, steps=evaluator.fitness_calls),
            )

    # NOTE[GX]: unused, kept for the unfinished statistics (24-dec-2026)
    # end = process_time_ns()

    byron_logging.info("SimpleEA: 🍦 [b]SimpleEA completed[/] ┈ %s", _elapsed(start, process=True))
    byron_logging.info(
        "SimpleEA: 🏆 %s",
        population[0].describe(include_fitness=True, include_structure=False, include_age=True, include_lineage=True),
    )
    # NOTE[GX]: no statistics of the operators at the end: see
    # byron.status.operators_stats (20-dec-2026)
    return population
