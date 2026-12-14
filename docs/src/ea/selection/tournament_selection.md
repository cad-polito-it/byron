# tournament_selection

Function, defined in `/src/byron/ea/selection.py`.

## Overview

Selects one individual with a tournament: it draws `tournament_size` contenders at random, with replacement, and returns the fittest, or the one with the highest score if a `tournament_cost_function` is given. The fractional part of the size is meant as the probability of one extra contender, but a fractional size fails, because `range()` needs an integer (known bug L2). The second branch, which calls `tournament_selection_with_cost`, is unreachable.

## Pseudocode

```text
assert tournament_size ≥ 1                                                       # (1)
C ← [choice(population.individuals) for 1 … tournament_size]                     # (2)
if boolean(p_true = tournament_size mod 1): C += [choice(population.individuals)] # (3)
if cost function: return argmax over C of cost_function                          # (4)
return argmax over C of fitness                                                  # (5)
```

## Steps

1. In paranoia mode, check that the size is at least 1.
2. Draw the contenders uniformly, with replacement.
3. Add one more with probability equal to the fractional part of the size (0 for an integer size; the draw still consumes a random number).
4. With a cost function, return the contender with the highest score, the first among ties.
5. Otherwise return the fittest contender, the first among equally fit ones.
