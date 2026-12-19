> This file is part of [**Byron v0.8**](https://pypi.org/project/byron/)\
> Copyright ©️ 2023-26 Giovanni Squillero and Alberto Tonda\
> SPDX-License-Identifier: [Apache-2.0](https://opensource.org/license/apache-2-0/)

# Population.sort

Method of `Population`, defined in `src/byron/classes/population.py`.

## Overview

Sorts the individuals from the best to the worst, by successive fronts: the first front holds the individuals that are equal to or dominate every other remaining individual, and so on. Within a front, individuals are ordered by fitness and then newest first. With a total order (all the built-in fitness classes), the fronts are just the groups of equal fitness, from the best. All individuals must have a fitness. With a fitness that implements true Pareto dominance, two incomparable individuals belong to no front and the loop never ends (M12).

## Pseudocode

```text
S ← set(individuals);  result ← []                                       # (1)
while S ≠ ∅:                                                             # (2)
    F ← {a ∈ S | ∀ b ∈ S: a.fitness = b.fitness or a.fitness ≫ b.fitness}  # (2)
    S ← S − F                                                            # (3)
    result += sorted(F, key = (fitness, −id))                            # (4)
self._individuals ← result                                               # (5)
```

## Steps

1. Put all the individuals in a set.
2. Compute the current front: the individuals whose fitness equals or dominates (`>>`) that of every remaining individual. This compares every pair, per front (L30).
3. Remove the front from the remaining individuals. If the front is empty, nothing is removed and the loop does not end.
4. Append the front sorted by fitness and then by decreasing id, so that newer individuals come first among equals.
5. Replace the list of individuals with the sorted one. The list of fronts is computed but not used.
