# topk_tournament_ea

Function, defined in `/src/byron/ea/topk_tournament_ea.py`.

## Overview

The same self-adaptive (μ + λ) algorithm as `simple_ea`, but parents are chosen with top-k tournaments: each tournament draws `tournament_size` individuals and returns the best `max_selectable`. One tournament is run per parent, the winners are concatenated, and only the first `num_parents` are kept. With the defaults (`tournament_size=2`, `max_selectable=2`) a tournament returns both candidates, so there is no selection pressure, and a crossover discards its second tournament (PROBLEMS.md M15). It shares the crashes of `simple_ea` without `target_fitness` (known bug C2) and with `lifespan` (known bug C3), and calls the cost function with the wrong arguments (known bug M7).

## Pseudocode

```text
set up checkpoints, the population, the stopping conditions, the operators and the Estimator,
    and create or resume generation 0, as simple_ea does                                     # (1)
while no stopping condition holds:                                                           # (2)
    s ← E.strength(entropy);  offspring ← []                                                 # (2)
    repeat lambda_ times:                                                                    # (3)
        op ← E.take();  parents ← []                                                         # (3)
        repeat op.num_parents times:                                                         # (4)
            log info                                                                         # (4)
            parents += top_k_tournament_selection(population, tournament_size, max_selectable,  # (4)
                                                  tournament_cost_function, with_replacement)   # (4)
            log info                                                                         # (4)
        parents ← parents[:op.num_parents]                                                   # (5)
        offspring += op(*parents, strength = s) if op takes strength else op(*parents)       # (6)
    if offspring = ∅: log warning                                                            # (7)
    if lifespan is not None: population.life_cycle(lifespan, 1, top_n)                       # (7)
    population += offspring;  evaluator(population);  population.sort()                      # (7)
    population.individuals[mu:] ← []                                                         # (7)
    if best.fitness ≪ population[0].fitness: best ← population[0];  log new best             # (8)
    save checkpoint;  call callback;  log end of generation                                  # (8)
log statistics of get_operators();  return population                                        # (9)
```

## Steps

1. Everything before the main loop is the same as in `simple_ea`, with `TopK-TournamentEA` in the messages: checkpoints and resuming, stopping conditions (`stopper`, `max_generation`, `target_fitness`), operators, `Estimator`, and generation 0.
2. At each generation, ask the estimator for the strength.
3. For each of the `lambda_` operator calls, choose the operator with the estimator.
4. For each parent the operator needs, run a top-k tournament and append all its winners, logging two INFO messages per tournament (known bug L4).
5. Keep only the first `num_parents` winners, which all come from the first tournament when it returns enough of them, and may be the same individual twice (known bug L1).
6. Call the operator, with the strength if it accepts one.
7. Warn if there are no offspring, apply the life cycle if `lifespan` is set, add the offspring, evaluate, sort and truncate to `mu`, as `simple_ea` does.
8. Record and log a new best, save the checkpoint, call the callback, and log the end of the generation.
9. Log the best individual and the statistics of the built-in operators, and return the population.
