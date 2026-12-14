# tournament_selection_with_cost

Function, defined in `/src/byron/ea/selection.py`.

## Overview

A tournament that ranks the contenders by a cost function (higher is better) and, among ties, by fitness, preferring the lower fitness, since it negates it. It is exported but unreachable from `tournament_selection` (known bug L2), and the negation fails for fitness classes that do not support it, such as vectors.

## Pseudocode

```text
C ← [choice(population.individuals) for 1 … tournament_size]                     # (1)
if boolean(p_true = tournament_size mod 1): C += [choice(population.individuals)] # (1)
return argmax over C of (cost_fn(i), −i.fitness)                                 # (2)
```

## Steps

1. Draw the contenders as `tournament_selection` does.
2. Return the contender with the highest cost and, among ties, the lowest fitness.
