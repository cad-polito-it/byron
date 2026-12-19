> This file is part of [**Byron v0.8**](https://pypi.org/project/byron/)\
> Copyright ©️ 2023-26 Giovanni Squillero and Alberto Tonda\
> SPDX-License-Identifier: [Apache-2.0](https://opensource.org/license/apache-2-0/)

# Individual.fitness

Property of `Individual`, with a setter, defined in `src/byron/classes/individual.py`.

## Overview

The fitness of the individual. It can be set only once, normally by the evaluator. Setting it also updates the statistics of the operator that created the individual: a success if the new fitness is better than that of every parent, a failure if it is worse than that of every parent. Parents are weak proxies, and those already removed from the population, e.g. by `lifespan`, are skipped, as are those without a fitness. An individual without an operator, e.g. built by hand or a clone, updates no statistics. The `Estimator` uses these counts to choose the operators.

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
    if F and all(value ≫ f for f in F):                                             # (5)
        self._lineage.operator.stats.successes += 1                                 # (5)
    else if F and all(value ≪ f for f in F):                                        # (6)
        self._lineage.operator.stats.failures += 1                                  # (6)
    log debug                                                                       # (7)
```

## Steps

1. The getter checks, in paranoia mode, that the fitness is set (`AssertionError` otherwise); without paranoia it returns `None` for an unevaluated individual.
2. The setter checks, in paranoia mode, the type of the value and that no fitness was set before.
3. Store the fitness.
4. Without a lineage (an individual built by hand) or without an operator (a clone), log the fitness and stop: there are no statistics to update. Before 17-Dec-2026 the setter raised `AttributeError` in both cases (known bug M9). Otherwise, collect the fitness of each parent that still exists and has one: the lineage holds the parents as `weakref.proxy` objects, and reading a parent that was garbage-collected, e.g. removed by `lifespan` before its offspring were evaluated, raises `ReferenceError`, which skips it.
5. Compare the new fitness with those of the parents, using the dominance operator `>>` of the fitness class. If it dominates every parent, count a success for the operator. Before 18-Dec-2026 it was enough to dominate one parent, so an offspring between its two parents counted as a success, which over-rewarded the crossovers (known bug M23).
6. Otherwise, if every parent dominates it, count a failure. An offspring between its parents, equal to one of them, or without any parent left, counts as neither.
7. Log the fitness at DEBUG level.
