# Individual.fitness

Property of `Individual`, with a setter, defined in `src/byron/classes/individual.py`.

## Overview

The fitness of the individual. It can be set only once, normally by the evaluator. Setting it also updates the statistics of the operator that created the individual, once per call of the operator: the offspring of a call share a `Brood`, and the call counts a success when one of them is better than every parent, a failure when all of them are worse than every parent. Parents are weak proxies, and those already removed from the population, e.g. by `lifespan`, are skipped, as are those without a fitness. An individual without an operator, e.g. built by hand or a clone, updates no statistics. The `OperatorPicker` of `simple_ea` reads these counts to choose the operators, at the end of each generation.

## Pseudocode

```text
get:
    assert self.finalized                                                           # (1)
    return self._fitness                                                            # (1)
set(value):
    assert self._check_fitness(value)                                               # (2)
    self._fitness ← value                                                           # (3)
    if no lineage or no operator: log debug;  return                                 # (4)
    F ← [p.fitness for each parent p still alive and evaluated]                     # (4)
    B ← self._lineage.brood;  if F = ∅ or B is None: log debug;  return             # (4)
    better ← all(value ≫ f for f in F)                                              # (5)
    B.all_worse ← B.all_worse and all(value ≪ f for f in F);  B.evaluated += 1      # (6)
    if better and not B.succeeded:                                                  # (5)
        B.succeeded ← True;  self._lineage.operator.stats.successes += 1            # (5)
    else if B.evaluated = B.size and B.all_worse:                                   # (6)
        self._lineage.operator.stats.failures += 1                                  # (6)
    log debug                                                                       # (7)
```

## Steps

1. The getter checks, in paranoia mode, that the fitness is set (`AssertionError` otherwise); without paranoia it returns `None` for an unevaluated individual.
2. The setter checks, in paranoia mode, the type of the value and that no fitness was set before.
3. Store the fitness.
4. Without a lineage (an individual built by hand) or without an operator (a clone), log the fitness and stop: there are no statistics to update. Before 17-Dec-2026 the setter raised `AttributeError` in both cases (known bug M9). Otherwise, collect the fitness of each parent that still exists and has one: the lineage holds the parents as `weakref.proxy` objects, and reading a parent that was garbage-collected, e.g. removed by `lifespan` before its offspring were evaluated, raises `ReferenceError`, which skips it. Without any parent left, or without a brood (an individual loaded from a checkpoint), nothing is counted; initializers have no parents, so they never succeed nor fail.
5. Compare the new fitness with those of the parents, using the dominance operator `>>` of the fitness class. If it dominates every parent, and no other offspring of the same call did, count a success for the operator. Before 18-Dec-2026 it was enough to dominate one parent, so an offspring between its two parents counted as a success, which over-rewarded the crossovers (known bug M23); before 22-Dec-2026 each offspring counted, so a crossover with two better offspring counted two successes.
6. Record in the brood whether every parent dominates this offspring too. When the last offspring of the brood gets its fitness, and every parent dominated all of them, count a failure for the call. An offspring between its parents, or equal in fitness to one of them, prevents the failure; an offspring that is never evaluated, e.g., dropped before the evaluation, prevents it as well.
7. Log the fitness at DEBUG level.
