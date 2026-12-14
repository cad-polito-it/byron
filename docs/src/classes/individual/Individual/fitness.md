# Individual.fitness

Property of `Individual`, with a setter, defined in `/src/byron/classes/individual.py`.

## Overview

The fitness of the individual. It can be set only once, normally by the evaluator. Setting it also updates the statistics of the operator that created the individual: a success if the new fitness is better than a parent, a failure if it is worse. The `Estimator` uses these counts to choose the operators.

## Pseudocode

```text
get:
    assert self.finalized                                                           # (1)
    return self._fitness                                                            # (1)
set(value):
    assert self._check_fitness(value)                                               # (2)
    self._fitness ← value                                                           # (3)
    P ← self._lineage.parents                                                       # (4)
    if any(value ≫ p.fitness for p in P)                                            # (4)
       and any(value ≫ p.fitness or not value.is_distinguishable(p.fitness) for p in P):  # (4)
        self._lineage.operator.stats.successes += 1                                 # (4)
    else if any(value ≪ p.fitness for p in P)                                       # (5)
       and any(value ≪ p.fitness or not value.is_distinguishable(p.fitness) for p in P):  # (5)
        self._lineage.operator.stats.failures += 1                                  # (5)
    log debug                                                                       # (6)
```

## Steps

1. The getter checks, in paranoia mode, that the fitness is set (`AssertionError` otherwise); without paranoia it returns `None` for an unevaluated individual.
2. The setter checks, in paranoia mode, the type of the value and that no fitness was set before.
3. Store the fitness.
4. Compare it with the fitness of each parent, using the dominance operator `>>` of the fitness class. If it dominates at least one parent, count a success for the operator. The second condition is implied by the first, so success means "better than at least one parent", which over-rewards crossovers (PROBLEMS.md M13).
5. Otherwise, if it is dominated by at least one parent, count a failure. If neither, nothing is counted.
6. Log the fitness at DEBUG level. The setter fails with `AttributeError` when there is no lineage or no operator, e.g., for individuals built by hand or clones (known bug M9), and with `ReferenceError` when a parent has been garbage-collected, e.g., with `lifespan` (known bug C3).
