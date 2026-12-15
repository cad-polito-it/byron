# vanilla_ea

Function, defined in `src/byron/ea/vanilla_ea.py`.

## Overview

A plain (μ + λ) evolutionary algorithm: `mu` random individuals, then at each generation `lambda_` operator calls, each with an operator chosen uniformly among the built-in ones and parents chosen with tournaments of `tournament_size` contenders (2 by default), with the default strength; offspring are added, the population is evaluated, sorted and truncated to `mu`. It stops at `max_generation` or when the best reaches `max_fitness`. It saves a JSON checkpoint at each generation and can resume from one. It replaces `SElement.is_valid` with its debug version for the whole process (known bug L3).

## Pseudocode

```text
SElement.is_valid ← SElement._is_valid_debug                                     # (1)
cp ← Checkpointer(checkpoint_file, 'VanillaEA')                                  # (2)
population ← cp.start(top_frame, population, resume)                             # (2)
ops0 ← initializers in get_operators();  assert ops0 ≠ ∅                         # (3)
ops ← other operators in get_operators();  assert ops ≠ ∅                        # (3)
if population is None:                                                           # (4)
    population ← Population(top_frame, population_extra_parameters)              # (4)
    gen0 ← [];  while len(gen0) < mu: gen0 += choice(ops0)(top_frame = top_frame)  # (4)
    population += gen0;  evaluator(population);  population.sort()               # (4)
    best ← population[0];  log new best;  cp.save(population)                    # (4)
else: best ← population[0]                                                       # (5)
stops ← [population.generation ≥ max_generation]                                 # (6)
if max_fitness is not None: stops += [best.fitness = max_fitness or best.fitness ≫ max_fitness]  # (6)
while no stopping condition holds:                                               # (7)
    offspring ← []                                                               # (7)
    repeat lambda_ times:                                                        # (7)
        op ← choice(ops)                                                         # (7)
        offspring += op(*[tournament_selection(population, tournament_size) for 1 … op.num_parents])  # (7)
    if offspring = ∅: log warning                                                # (8)
    population += offspring;  evaluator(population);  population.sort()          # (8)
    population.individuals[mu:] ← []                                             # (8)
    old ← best;  best ← population[0]                                            # (9)
    if best.fitness ≫ old.fitness: log new best                                  # (9)
    cp.save(population);  log end of generation                                  # (10)
log completion and best;  return population                                      # (11)
```

## Steps

1. Patch `SElement.is_valid` globally, so that every failing check is logged at DEBUG level, in this and all later runs.
2. Set up the checkpoints and decide the starting population: a resumed checkpoint, the given population, or none.
3. Take the initializers and the other operators from `get_operators()`; there is no `operators` argument, so user-defined operators are never used. In paranoia mode, check that both lists are non-empty.
4. For a new run, create the population, call random initializers until there are at least `mu` individuals, add them, evaluate, sort, log the best and save a checkpoint.
5. When resuming, the best is the first individual of the loaded population.
6. Build the stopping conditions: the generation limit (required, since `None` would fail the comparison), and the target fitness, converted with `make_fitness` if needed (known bug M2).
7. Create the offspring: `lambda_` times, choose an operator uniformly and call it on parents selected by tournaments, with its default strength.
8. Warn if there are no offspring, then add them, evaluate, sort and truncate to `mu`.
9. Log the new best if it dominates the previous one.
10. Save the checkpoint and log the end of the generation with the entropy, at most once per second (five in a notebook).
11. Log the completion and the best individual, and return the population. There is no `lifespan`, no `stopper`, no callback, and no operator statistics in the log.
