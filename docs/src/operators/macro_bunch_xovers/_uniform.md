# _uniform

Private function, defined in `src/byron/operators/macro_bunch_xovers.py`.

## Overview

Uniform crossover of two compatible bunches of the same size: each position of the first offspring takes, with probability `strength / 2`, the macro of the second bunch, and otherwise keeps the macro of the first; the second offspring takes the other macro of each position. With the default `strength` of 1, it is a classic uniform crossover. Aborts if the parents have no compatible pair of non-empty bunches of the same size, or if a reference cannot get a new target; an offspring equal to one of the parents is dropped by the `@genetic_operator` wrapper, which aborts the call if none is left. Used by the genetic operators `macro_bunch_uniform_exact`, `_approx_1`, `_approx_2` and `_any`, which set `limit_context`.

## Pseudocode

```text
accept(n1, n2) ← n1 = n2 > 0                                        # (1)
draw(n1, n2):                                                       # (2)
    swapped[i] ← random_float(0, 1) < strength / 2, for i < n1      # (2)
    plan1[i] ← (1, i) if swapped[i] else (0, i)                     # (3)
    plan2[i] ← (0, i) if swapped[i] else (1, i)                     # (3)
return _crossover(parent1, parent2, limit_context, accept, draw)    # (4)
```

## Steps

1. Accept only pairs of non-empty bunches of the same size.
2. Draw, for each position, whether the first offspring takes the macro of the second bunch.
3. Build the two complementary plans.
4. Let `_crossover` choose the pair, build the two offspring, and check that they differ from the parents.
