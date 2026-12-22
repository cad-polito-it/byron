# simple_ea

Function, defined in `src/byron/ea/simple_ea.py`.

## Overview

A self-adaptive (μ + λ) evolutionary algorithm. `top_frame` is cast to a frame with `as_frame` (since 20-Dec-2026): a macro, or a string, becomes a sequence of one macro, with a friendly hint; a list, a tuple or a set becomes a sequence or an alternative. It creates `mu` individuals, then at each generation draws operators with an `OperatorPicker` until `lambda_` calls have worked, i.e., created something (since 22-Dec-2026; before, `lambda_` was the number of operator calls, aborted ones included, and a generation could be empty), adds the offspring to the population, evaluates and sorts it, and keeps the best `mu`. Each parent is picked with a tournament of `tournament_size` contenders, compared by fitness. Since 21-Dec-2026, `mu` (10), `lambda_` (20), `strength` (0.5, adapted with the 1/5 success rule over the last `ERA` generations), `tournament_size` (2) and `max_generation` (100, constant) come from a `ParameterPicker`, set through `parameters` (named `parameter_picker_init` before 22-Dec-2026; `μ` and `λ` are valid aliases of `mu` and `lambda_`), and the operator picker, a dynamic outcome bandit, is set through `operator_picker_init`; before, they were arguments of `simple_ea`, with `rewards`, `temperature` and `entropy`, which steered the `Estimator` the two pickers replaced. Both pickers are updated at the end of every generation, the parameter picker with the operator calls of the generation, how many aborted and how many succeeded. It stops at `max_generation`, when the best reaches `max_fitness`, or when `stopper` says so. It saves a JSON checkpoint at each generation and can resume from one. A new run resets the statistics of the operators, so that consecutive runs in a process with the same seed are identical; a resumed run keeps those of the checkpoint. It logs at INFO level that runs in different processes may still differ (known bug M13). From the start, generation 0 included, a progress bar at level INFO shows the generations, against `max_generation` (pulsing without it), starting from the generation of a resumed population.

## Pseudocode

```text
if top_frame is a macro or a str: assert syntax_warning_hint(…)                                    # (1)
top_frame ← as_frame(top_frame)                                                                     # (1)
log info: runs in different processes may differ (M13)                                              # (1)
cp ← Checkpointer(checkpoint_file, 'SimpleEA')                                                      # (1)
population ← cp.start(top_frame, population, resume)                                                # (1)
resuming ← population is not None                                                                   # (2)
if not resuming: population ← Population(top_frame, population_extra_parameters)                    # (2)
else: population.update_extra_parameters(population_extra_parameters)                                # (2)
operators ← operators or get_operators()                                                            # (2)
if not resuming: op.stats ← Statistics() for op in distinct(get_operators() + operators)          # (2)
stops ← [stopper(population)] if stopper                                                            # (3)
      + [population.generation ≥ P.max_generation] if P.max_generation is not None                  # (3)
      + [best.fitness = target or best.fitness ≫ target] if max_fitness                             # (3)
population.operators_gen0 ← initializers;  population.operators ← the others                        # (4)
if resuming: operator_picker_init ← saved ea_state.operator_picker_init | operator_picker_init       # (5)
O ← OperatorPicker(population.operators, **operator_picker_init)                                   # (5)
parameters ← {max_generation} | ParameterPicker.canonical(parameters or {})                      # (5)
P ← ParameterPicker(**parameters)                                                                 # (5)
if resuming: drop ea_state.estimator;  O.from_json(ea_state.operator_picker) if saved               # (5)
             P.from_json(ea_state.parameter_picker | parameters)                                          # (5)
start a progress bar of the generations, max_generation, max(population.generation, 0)             # (6)
if not resuming:                                                                                    # (6)
    gen0 ← [];  while len(gen0) < P.mu: gen0 += choice(initializers)(top_frame = top_frame)       # (6)
        if MAX_ATTEMPTS calls in a row aborted: raise ByronError naming their most frequent reason   # (6)
    population += gen0;  evaluator(population);  population.sort()                                  # (6)
    best ← population[0];  _set_target(best.fitness)                                                # (6)
    log new best;  O.update();  P.update(population);  save checkpoint;  call callback              # (6)
else: best ← population[0];  _set_target(best.fitness)                                              # (7)
while no stopping condition holds:                                                                  # (8)
    s ← P.strength;  offspring ← []                                                               # (8)
    calls ← aborts ← failures ← 0                                                                   # (9)
    while calls − aborts < P.lambda_:                                                             # (9)
        op ← O.pick()                                                                               # (9)
        parents ← [tournament_selection(population, P.tournament_size) for 1 … op.num_parents]    # (9)
        new ← op(*parents, strength = s) if op takes strength else op(*parents);  calls += 1        # (9)
        if new = ∅: aborts += 1;  failures += 1;  if failures = MAX_ATTEMPTS: raise ByronError      # (10)
        else: offspring += new;  failures ← 0                                                       # (9)
    if lifespan is not None: population.life_cycle(lifespan, 1, num_heroes)                         # (11)
    population += offspring;  evaluator(population);  population.sort()                             # (12)
    population.individuals[P.mu:] ← []                                                            # (12)
    if best.fitness ≪ population[0].fitness: best ← population[0];  log new best                    # (13)
    O.update();  P.update(population, calls, aborts);  save checkpoint;  call callback            # (14)
    update the bar;  log end of generation                                                          # (14)
stop the progress bar                                                                               # (8)
log the best;  return population                                                                    # (15)
```

## Steps

1. Cast `top_frame` to a frame with `as_frame`, after a friendly hint (`syntax_warning_hint`, in an `assert`, so not under `-O`) if it is a macro or a string; the cast itself also runs under `-O`. Set up the checkpoints and decide the starting population: a resumed checkpoint, the given population, or none. A run that does not resume deletes the existing checkpoints of its name first, with an INFO message for each.
2. Without a starting population, create an empty one; otherwise, i.e., when resuming or starting from `population`, apply `population_extra_parameters` over the extra parameters of the population (before 18-Dec-2026 they were ignored, known bug L34). Use the given operators or all those of `get_operators()`, built-in and registered (before 17-Dec-2026 user-defined operators were never found, known bug H4). For a new run, reset the statistics of all the operators, once each, in the order of `get_operators()` and then `operators`: they steer the `OperatorPicker`, and before 17-Dec-2026 they carried over from run to run, so consecutive runs with the same seed diverged (known bug M12). Before 18-Dec-2026 the operators were taken from a set, so their order depended on the hashes of the functions. A resumed run keeps the statistics restored from the checkpoint.
3. Build the stopping conditions. The generation limit is read from the parameter picker when it is checked: `None` means no limit, and 0 stops right after generation 0, the initialization (before 22-Dec-2026 a `max_generation` of 0 meant no limit). The target is checked or converted when the first fitness is known (steps 6 and 7), by the nested `_set_target(sample)`: a fitness must be of the type of `sample` (an `assert`, so in paranoia mode only); a plain value is converted with `fitness_like(value, sample)`, keeping the tolerances of a `Scalar` and the order of a reversed fitness, and the result is logged at INFO level. Before 17-Dec-2026 the value was converted with `make_fitness`, which could give another type than the fitness function, e.g. `Integer` for `16` against `Scalar` values, and crashed the first comparison (known bug M2).
4. Split the operators into initializers and the others.
5. Put the argument `max_generation` in `parameters`, where an entry of the same name wins (since 22-Dec-2026, `max_generation` is a constant parameter of the picker, and the stopping condition and the progress bar read it from there). Give the keys of `parameters` their canonical names, with `ParameterPicker.canonical` (since 22-Dec-2026: the Greek letters `μ` and `λ` are aliases of `mu` and `lambda_`; a value given twice, e.g., as both `mu` and `μ`, raises `TypeError`). Create the two pickers from their init dictionaries; unknown keys raise `TypeError`. When resuming, restore the state of the operator picker, if the checkpoint has one, and the values of the parameter picker, updated with those of `parameters`, so that the call wins as with `population_extra_parameters` (L34). The arguments of the operator picker are saved in `ea_state['operator_picker_init']` (fallback by name), and when resuming those given to the call replace them, as for the parameter picker (since 22-Dec-2026). A checkpoint saved by the `Estimator`, before 21-Dec-2026, gives fresh pickers, and its state is dropped. Before 21-Dec-2026, `max_generation=None` failed here, in the `Estimator` (M8).
6. Start a progress bar of the generations (`byron.logging.start_progress`, at level INFO), with total `max_generation` and completed the current generation (0 for a new population, still at −1), so that a resumed run starts where it was; since 20-Dec-2026 it starts before generation 0, which may take long, so that it shows at once. For a new run, call random initializers until there are at least `mu` individuals, and stop with `ByronError` if `MAX_ATTEMPTS` (10,000) calls in a row abort, instead of looping forever (known bug L33); the error names the most frequent reason of those aborts, which the `@genetic_operator` wrapper counts in the `abort_reasons` of each initializer (since 22-Dec-2026, when `random_individual` started to abort after one attempt); add them (generation 0), evaluate, sort, set the target from the fitness of the best, log the best, update the pickers, save a checkpoint (with the states of the pickers in `ea_state`), and call `checkpoint_callback`, logging its errors.
7. When resuming, the best is the first individual of the loaded population, and its fitness sets the target.
8. The progress bar is stopped when the loop ends, also on an exception. At each generation, ask the parameter picker for the strength.
9. Draw operators until `lambda_` calls have worked, i.e., returned some offspring, however many (before 22-Dec-2026 `lambda_` was the number of operator calls, aborted ones included, so a generation could be empty): pick an operator (`OperatorPicker.pick`, which also observes whether the previous call aborted), select each of its parents with a tournament of `tournament_size` contenders, and call it with the strength if it accepts one. A call that aborts is redrawn, and counted, with the total of calls, for the parameter picker, which gets both at the end of the generation. A crossover that returns two offspring counts as one call, so a generation has `lambda_` or more offspring.
10. Stop with `ByronError` if `MAX_ATTEMPTS` (10,000) calls in a row abort, instead of looping forever, naming the most frequent reason, as for the initializers. Before 22-Dec-2026 a generation without offspring only logged a warning.
11. With `lifespan`, age the population and remove the individuals older than `lifespan`, sparing the first `num_heroes`, the heroes. A generation always has offspring since 22-Dec-2026; before, one where every operator drawn aborted skipped this step (since 21-Dec-2026; before that it aged the population anyway, and a short lifespan could empty it, so that the next access to the best individual raised `IndexError`).
12. Add the offspring (a new generation), evaluate the unevaluated individuals, sort, and truncate to `mu`.
13. If the new first individual dominates the previous best, record and log it.
14. Update the pickers: the operator picker resolves the outcomes of the calls of the generation, now that the offspring are evaluated; the parameter picker gets the number of calls and of aborts (0 and 0 for generation 0). Save the checkpoint, with their states and the arguments of the operator picker, call the callback, move the progress bar to the current generation, and log the end of the generation with the entropy and the strength (σ) the generation used (since 22-Dec-2026), at most once per second (five in a notebook).
15. Log the best individual and return the population. Until 20-Dec-2026 it also logged the statistics of the built-in operators; call `byron.sys.operators_stats()` for them.
