# simple_ea

| 🖌️ |  |
| --- | --- |
| **Source** | [`ea/simple_ea.py`](https://github.com/cad-polito-it/byron/blob/alpha/src/byron/ea/simple_ea.py) |
| **Code time** | 24-Dec-2026 13:20:01 |
| **Commit** | [`bb57bc0`](https://github.com/cad-polito-it/byron/commit/bb57bc0715c2bb4b16f425ad1eeec743cacfc3a5) *style(src): replace star imports with explicit imports (plus uncommitted changes)* |
| **Doc time** | 25-Dec-2026 14:29:52 |

## Overview

A configurable self-adaptive evolutionary algorithm: it creates `mu` individuals with the initializers, then, at each generation, makes `lambda_` operator calls that create something, evaluates the offspring, sorts the population and keeps the best `mu`. The operators are picked by an [`OperatorPicker`](../operator_picker/OperatorPicker.md) (a dynamic outcome bandit), the parents by [`tournament_selection`](../selection/tournament_selection.md), and the numbers (`mu`, `lambda_`, `strength`, `tournament_size`, `max_generation`) by a [`ParameterPicker`](../parameter_picker/ParameterPicker.md). Aging, with `lifespan` and `num_heroes`, removes old individuals. A checkpoint is saved at each generation by a [`Checkpointer`](../checkpoint/Checkpointer.md), and `resume` goes on from one, with the pickers and the statistics of the evaluator restored from it.

At level INFO it logs each new best ([`_new_best`](_new_best.md), [`_individual_summary`](_individual_summary.md)), the population after each generation ([`_population_summary`](_population_summary.md), at most one line per second, one every five in a notebook) and, at the end, why the run stopped, the totals of the whole run ([`_run_summary`](_run_summary.md)) and the best individual. The totals ([`_RunTotals`](_RunTotals.md)) are saved in the checkpoint, so they include the previous sessions of a resumed run; a WARNING tells if it was resumed on a different machine.

The run stops when `stopper` returns true, when `max_generation` is reached, or when the best individual reaches or dominates `max_fitness` (a plain number is converted to the type of the fitness values after the first evaluation). It raises [`ByronError`](../../user_messages/exception/ByronError.md) if the initializers, or the operators, give nothing in `MAX_ATTEMPTS` (10,000) calls in a row, naming the most frequent abort reason. The pickers and the checkpoint are described in their own pages; the arguments are described in the docstring of the function. It returns the last population.

## Pseudocode

```text
top_frame ← as_frame(top_frame), warn if it is a macro or a str                        # [1]
log the start; checkpoint ← Checkpointer(checkpoint_file); population ← checkpoint.start(...)   # [2]
define _end_generation(pop, calls, aborts, successes)                                  # [3]
if population = None: population ← Population(top_frame); resuming ← False            # [4]
else: resuming ← True, update its extra parameters                                    # [4]
operators ← operators or get_operators()                                              # [5]
if ¬resuming: reset the statistics of all the operators, in the order given            # [5]
stopping_conditions ← named: stopper, max_generation reached, best reaches max_fitness # [6]
define _set_target(sample)                                                            # [7]
split the operators in initializers and the others                                    # [8]
operator_picker ← OperatorPicker(operators, saved init | given init)                   # [8]
parameter_picker ← ParameterPicker(canonical(parameters))                              # [9]
if resuming: restore the pickers and the statistics of the evaluator                  # [10]
totals ← _RunTotals(evaluator, operators, start, those saved); start ← totals.start   # [10]
start the progress bar                                                                # [11]
if ¬resuming:                                                                         # [12]
    gen0 ← mu individuals from random initializers; fail after MAX_ATTEMPTS aborts     # [12]
    evaluate, sort; best ← population[0]; _set_target; _new_best                        # [13]
    _end_generation(population); checkpoint_callback; log the population summary        # [14]
else: best ← population[0]; _set_target; log the best                                 # [15]
while no stopping condition holds, else keep the name of the first:                   # [16]
    strength, lambda_ ← from the parameter picker                                       # [17]
    while calls − aborts < lambda_:                                                    # [18]
        op ← operator_picker.pick(); parents ← tournaments; offspring ← op(parents)     # [18]
        if no offspring: count the abort; fail after MAX_ATTEMPTS in a row              # [19]
    if lifespan ≠ None: age the population, drop the elders                             # [20]
    population += offspring; evaluate; sort; keep mu                                    # [20]
    if best is beaten: best ← population[0]; _new_best                                  # [21]
    successes ← the new successes of the operators; _end_generation(...)                # [22]
    checkpoint_callback; progress; hesitant log of the population summary               # [23]
log the summary of the run and the best; return population                            # [24]
```

## Implementation

```python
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
    # [step 1]
    # NOTE[GX]: the top frame may be a macro or a string, used as a sequence
    # of one macro, with a hint (20-dec-2026)
    if isinstance(top_frame, str) or (isinstance(top_frame, type) and issubclass(top_frame, Macro)):
        assert syntax_warning_hint(
            "top_frame is a macro: expected a frame — it is used as a sequence of one macro",
            stacklevel_offset=1,
        )
    top_frame = as_frame(top_frame)

    # [step 2]
    # the clocks, the log of the start, and the checkpoint (to resume or to
    # delete the old ones); NOTE[GX]: a checkpoint at each generation, and resuming
    # (13-dec-2026)
    start = perf_counter_ns()
    silent_pause = 1
    if notebook_mode:
        silent_pause = 5
    byron_logging.info("SimpleEA: 🧬 [b]SimpleEA started[/]")
    byron_logging.info("SimpleEA: runs in different processes may differ, even with the same seed")
    checkpoint = Checkpointer(checkpoint_file, 'SimpleEA')
    population = checkpoint.start(top_frame, population, resume)

    # [step 3]
    # closing a generation: update the pickers, store their state and the
    # statistics of the evaluator in the population, then save the checkpoint
    def _end_generation(pop: Population, calls: int = 0, aborts: int = 0, successes: int = 0) -> None:
        operator_picker.update()
        parameter_picker.update(pop, calls=calls, aborts=aborts, successes=successes)
        pop.ea_state['operator_picker'] = operator_picker.to_json()
        pop.ea_state['operator_picker_init'] = OperatorPicker.init_to_json(operator_picker_init)
        pop.ea_state['parameter_picker'] = parameter_picker.to_json()
        # NOTE[GX]: the statistics of the evaluator, for the command line
        # (23-dec-2026)
        pop.ea_state['evaluator_stats'] = evaluator.stats_to_json()
        pop.ea_state['run'] = totals.to_json()
        checkpoint.save(pop)

    # [step 4]
    # a population given, or loaded from a checkpoint, means resuming
    if population is None:
        population = Population(top_frame, extra_parameters=population_extra_parameters, memory=False)
        is_resuming = False
    else:
        is_resuming = True
        byron_logging.info("SimpleEA: Resuming from checkpoint at generation %s", population.generation)
        if population_extra_parameters:
            population.update_extra_parameters(population_extra_parameters)

    # [step 5]
    if not operators:
        operators = get_operators()
    if not is_resuming:
        # NOTE[GX]: fix, the operators were reset in the order of a set of
        # functions, which hash by address; the order is now the one given
        # (18-dec-2026)
        for op in dict.fromkeys([*get_operators(), *operators]):
            op.stats = Statistics()

    # [step 6]
    # stopping conditions, with their names, checked before each generation
    # NOTE[GX]: named, to tell why the run stopped (27-dec-2026)
    stopping_conditions: list[tuple[str, Callable[[], bool]]] = list()
    if stopper:
        stopping_conditions.append(('stopper', lambda: stopper(population)))
    # (the limit is a parameter of the picker, created below)
    stopping_conditions.append(
        (
            'max_generation',
            lambda: (
                parameter_picker.max_generation is not None and population.generation >= parameter_picker.max_generation
            ),
        )
    )
    if max_fitness is not None:
        stopping_conditions.append(('max_fitness', lambda: best.fitness == max_fitness or best.fitness >> max_fitness))

    def _stop_reason() -> str | None:
        return next((name for name, is_met in stopping_conditions if is_met()), None)

    # [step 7]
    # converts max_fitness to the type of the fitness values (see M2), or
    # checks that it already is of that type (paranoia only)
    def _set_target(sample: FitnessABC) -> None:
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

    # [step 8]
    # initializers (num_parents None) for generation 0, the others for the
    # rest. NOTE[GX]: the Estimator is replaced by two pickers, one for the
    # operators (a dynamic outcome bandit) and one for the parameters, set
    # through their init dictionaries; a checkpoint of the Estimator gives
    # fresh pickers (21-dec-2026)
    # NOTE[GX]: the arguments of the operator picker are saved with the
    # population, so that its table can be shown later; when resuming, those
    # given to the call replace the saved ones (22-dec-2026)
    population.operators_gen0 = [op for op in operators if op.num_parents is None]
    population.operators = [op for op in operators if op.num_parents is not None]
    if is_resuming:
        saved_init = OperatorPicker.init_from_json(
            population.operators, population.ea_state.get('operator_picker_init', dict())
        )
        operator_picker_init = saved_init | (operator_picker_init or dict())
    operator_picker = OperatorPicker(population.operators, **(operator_picker_init or {}))

    # [step 9]
    # NOTE[GX]: `μ` and `λ` are aliases of `mu` and `lambda_` (22-dec-2026)
    # NOTE[GX]: `max_generation` is only a constant parameter of the picker,
    # no longer an argument of the call; it defaults to 100 (23-dec-2026)
    parameters = ParameterPicker.canonical(parameters or {})
    parameter_picker = ParameterPicker(**parameters)

    # [step 10]
    # restore the state saved in the checkpoint; the values given to the
    # call replace the saved ones, see L34; the evaluator goes on from the saved
    # statistics, unless it has its own
    if is_resuming:
        population.ea_state.pop('estimator', None)
        if 'operator_picker' in population.ea_state:
            operator_picker.from_json(population.ea_state['operator_picker'])
        parameter_picker.from_json(population.ea_state.get('parameter_picker', {}) | parameters)
        if 'evaluator_stats' in population.ea_state and not evaluator.fitness_calls:
            evaluator.stats_from_json(population.ea_state['evaluator_stats'])
    # after the statistics are reset or restored
    totals = _RunTotals(evaluator, operator_picker.operators, start, population.ea_state.get('run'))
    start = totals.start

    # [step 11]
    # NOTE[GX]: a progress bar of the generations, at level INFO; without
    # max_generation it pulses (16-dec-2026)
    # NOTE[GX]: the bar starts before generation 0, which may take long, so
    # that it shows at once; a new population is at generation -1 until then
    # (20-dec-2026)
    with byron_logging.start_progress(
        "SimpleEA: Generations", total=parameter_picker.max_generation, completed=max(population.generation, 0)
    ):
        if not is_resuming:
            # [step 12]
            # generation 0: call random initializers until there are mu
            # individuals; a valid one resets the count of aborts in a row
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
            # [step 13]
            population += gen0
            evaluator(population)
            population.sort()
            best = population[0]
            _set_target(best.fitness)
            _new_best(population)

            # [step 14]
            # a failure of the callback is logged, never raised
            _end_generation(population)
            if checkpoint_callback:
                try:
                    checkpoint_callback(population, population.generation)
                except Exception as e:
                    byron_logging.error("SimpleEA: Checkpoint callback error: %s", e)

            if byron_logging.is_enabled_for(byron_logging.INFO):
                summary = _population_summary(population, evaluator, parameter_picker.strength, start, start)
                byron_logging.hesitant_log(silent_pause, LOGGING_INFO, "SimpleEA: %s", summary)
        else:
            # [step 15]
            # when resuming, the best is already in population[0] after loading
            best = population[0]
            _set_target(best.fitness)
            if byron_logging.is_enabled_for(byron_logging.INFO):
                byron_logging.info("SimpleEA: Resumed with best %s", _individual_summary(population))

        # [step 16]
        # begin evolution!
        while (stop_reason := _stop_reason()) is None:
            generation_start = perf_counter_ns()
            new_individuals = list()
            # [step 17]
            strength = parameter_picker.strength
            lambda_ = parameter_picker.lambda_
            calls, aborts, failures = 0, 0, 0
            # NOTE[GX]: the successes are counted by the operators when the
            # offspring are evaluated; the generation's are the difference
            # (22-dec-2026)
            successes_before = sum(op.stats.successes for op in operator_picker.operators)
            failures_before = sum(op.stats.failures for op in operator_picker.operators)
            reasons = Counter()
            # [step 18]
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
                # only the mutations take the strength
                if 'strength' in signature(op).parameters:
                    new = op(*parents, strength=strength)
                else:
                    new = op(*parents)
                calls += 1
                if new:
                    new_individuals += new
                    failures, reasons = 0, Counter()
                    continue
                # [step 19]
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

            # [step 20]
            # aging, then the offspring join, and the best mu survive
            if lifespan is not None:
                population.life_cycle(lifespan, 1, num_heroes)
            population += new_individuals
            evaluator(population)
            population.sort()
            population.individuals[parameter_picker.mu :] = []

            # [step 21]
            # `<<` means "worse than"
            if best.fitness << population[0].fitness:
                best = population[0]
                _new_best(population)

            # [step 22]
            successes = sum(op.stats.successes for op in operator_picker.operators) - successes_before
            _end_generation(population, calls, aborts, successes)

            # [step 23]
            if checkpoint_callback:
                try:
                    checkpoint_callback(population, population.generation)
                except Exception as e:
                    byron_logging.error("SimpleEA: Checkpoint callback error: %s", e)

            byron_logging.progress(completed=population.generation)
            if byron_logging.is_enabled_for(byron_logging.INFO):
                outcomes = (
                    successes,
                    sum(op.stats.failures for op in operator_picker.operators) - failures_before,
                    aborts,
                )
                summary = _population_summary(population, evaluator, strength, start, generation_start, outcomes)
                byron_logging.hesitant_log(silent_pause, LOGGING_INFO, "SimpleEA: %s", summary)

    # [step 24]
    # NOTE[GX]: no statistics of the operators at the end: see
    # byron.status.operators_stats (20-dec-2026)
    # NOTE[GX]: unused, kept for the unfinished statistics (24-dec-2026)
    # end = process_time_ns()
    if byron_logging.is_enabled_for(byron_logging.INFO):
        # NOTE[GX]: the totals of the run, not the last generation (27-dec-2026)
        last, evaluations, outcomes = _run_summary(population, totals, stop_reason)
        byron_logging.info("SimpleEA: 🍦 [b]SimpleEA completed[/] ┈ %s", last)
        byron_logging.info("SimpleEA: %s", evaluations)
        byron_logging.info("SimpleEA: %s", outcomes)
        byron_logging.info("SimpleEA: 🏆 %s", _individual_summary(population))
    return population
```
