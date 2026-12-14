# simple_ea

Function, defined in `/src/byron/ea/simple_ea.py`.

## Overview

A self-adaptive (μ + λ) evolutionary algorithm. It creates `mu` individuals, then at each generation creates `lambda_` offspring, each with an operator chosen by the `Estimator` (which also sets the strength), adds them to the population, evaluates and sorts it, and keeps the best `mu`. Parents are picked with a tournament of size 1, i.e., uniformly: the selective pressure comes only from the truncation. It stops at `max_generation`, when the best reaches `target_fitness`, or when `stopper` says so. It saves a JSON checkpoint at each generation and can resume from one. Without `target_fitness` it crashes before generation 0 (known bug C2); with `lifespan` it may crash when parents die before their offspring are evaluated (known bug C3).

## Pseudocode

```text
cp ← Checkpointer(checkpoint_file, 'SimpleEA')                                          # (1)
population ← cp.start(top_frame, population, resume)                                    # (1)
resuming ← population is not None                                                       # (2)
if not resuming: population ← Population(top_frame, population_extra_parameters)        # (2)
stops ← [stopper(population)] if stopper                                                # (3)
      + [population.generation ≥ max_generation] if max_generation                      # (3)
      + [best.fitness = target or best.fitness ≫ target] if target_fitness              # (3)
operators ← operators or get_operators()                                                # (4)
population.operators_gen0 ← initializers;  population.operators ← the others            # (4)
E ← Estimator(population, max_generation, rewards, population.operators, target_fitness, temperature)  # (5)
if resuming and the checkpoint has an estimator state: E.from_json(it)                  # (5)
if not resuming:                                                                        # (6)
    gen0 ← [];  while len(gen0) < mu: gen0 += choice(initializers)(top_frame = top_frame)  # (6)
    population += gen0;  evaluator(population);  population.sort()                      # (6)
    best ← population[0];  log new best;  save checkpoint;  call callback               # (6)
else: best ← population[0]                                                              # (7)
while no stopping condition holds:                                                      # (8)
    s ← E.strength(entropy);  offspring ← []                                            # (8)
    repeat lambda_ times:                                                               # (9)
        op ← E.take()                                                                   # (9)
        parents ← [tournament_selection(population, 1, tournament_cost_function) for 1 … op.num_parents]  # (9)
        offspring += op(*parents, strength = s) if op takes strength else op(*parents)  # (9)
    if offspring = ∅: log warning                                                       # (10)
    if lifespan is not None: population.life_cycle(lifespan, 1, top_n)                  # (11)
    population += offspring;  evaluator(population);  population.sort()                 # (12)
    population.individuals[mu:] ← []                                                    # (12)
    if best.fitness ≪ population[0].fitness: best ← population[0];  log new best        # (13)
    save checkpoint;  call callback;  log end of generation                             # (14)
log statistics of get_operators();  return population                                   # (15)
```

## Steps

1. Set up the checkpoints and decide the starting population: a resumed checkpoint, the given population, or none. A run refuses to start if a checkpoint already exists and `resume` is false.
2. Without a starting population, create an empty one.
3. Build the stopping conditions. A non-fitness target is converted with `make_fitness`, which may produce a fitness type different from the evaluator's (known bug M2).
4. Use the given operators or all the built-in ones (user-defined operators are not discovered, known bug H4), split into initializers and the others.
5. Create the `Estimator`, and restore its state when resuming. `max_generation=None` fails here (known bug M8).
6. For a new run, call random initializers until there are at least `mu` individuals, add them (generation 0), evaluate, sort, log the best, save a checkpoint (with the estimator state in `ea_state`), and call `checkpoint_callback`, logging its errors.
7. When resuming, the best is the first individual of the loaded population.
8. At each generation, ask the estimator for the strength, which may also switch between exploration and exploitation.
9. Create `lambda_` batches of offspring: choose an operator, draw its parents uniformly (a tournament of size 1, with the optional cost function), and call it with the strength if it accepts one. A parent selection is logged at INFO level each time (known bug L4). An operator may return no offspring.
10. Warn if no offspring at all was created.
11. With `lifespan`, age the population and remove the individuals older than `lifespan`, sparing the first `top_n`.
12. Add the offspring (a new generation), evaluate the unevaluated individuals, sort, and truncate to `mu`.
13. If the new first individual dominates the previous best, record and log it.
14. Save the checkpoint, call the callback, and log the end of the generation with the entropy, at most once per second (five in a notebook).
15. Log the best individual and the statistics of the built-in operators, which may differ from those used (PROBLEMS.md L24), and return the population.
