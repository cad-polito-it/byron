> This file is part of [**Byron v0.8**](https://pypi.org/project/byron/)\
> Copyright ©️ 2023-26 Giovanni Squillero and Alberto Tonda\
> SPDX-License-Identifier: [Apache-2.0](https://opensource.org/license/apache-2-0/)

# tournament_selection

Function, defined in `src/byron/ea/selection.py`.

## Overview

Selects one individual with a tournament: it draws `tournament_size` contenders at random, with replacement, and returns the fittest. The integer part of the size is the number of contenders, and the fractional part the probability of one more: 2.5 means 2 or 3 contenders with equal odds. Contenders are compared only by fitness; any other criterion belongs to the fitness class. `simple_ea` uses it to select each parent, with a default size of 2.

## Pseudocode

```text
assert tournament_size ≥ 1                                                       # (1)
C ← [choice(population.individuals) for 1 … int(tournament_size)]                # (2)
if boolean(p_true = tournament_size mod 1): C += [choice(population.individuals)] # (3)
return argmax over C of fitness                                                  # (4)
```

## Steps

1. In paranoia mode, check that the size is at least 1.
2. Draw as many contenders as the integer part of the size, uniformly, with replacement.
3. Add one more with probability equal to the fractional part of the size (0 for an integer size; the draw still consumes a random number).
4. Return the fittest contender, the first among equally fit ones.
