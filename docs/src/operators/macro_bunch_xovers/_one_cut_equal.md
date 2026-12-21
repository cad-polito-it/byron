# _one_cut_equal

Private function, defined in `src/byron/operators/macro_bunch_xovers.py`.

## Overview

One-cut crossover of two compatible bunches of the same size, with at least two macros: a cut `P`, strictly inside the bunches, is drawn, and the first offspring takes the macros of the first bunch before `P`, then those of the second from `P` on; the second offspring takes the other macros. The sizes do not change. `strength` is ignored. Aborts if the parents have no compatible pair of bunches of the same size, or if a reference cannot get a new target; an offspring equal to one of the parents is dropped by the `@genetic_operator` wrapper, which aborts the call if none is left. Used by the genetic operators `macro_bunch_one_cut_equal_exact`, `_approx_1`, `_approx_2` and `_any`, which set `limit_context`.

## Pseudocode

```text
accept(n1, n2) ← n1 = n2 ≥ 2                                        # (1)
draw(n1, n2):                                                       # (2)
    P ← random_int(1, n1)                                           # (2)  1 ≤ P < n1
    return B1[:P] + B2[P:], B2[:P] + B1[P:]                         # (3)  as plans, with _join
return _crossover(parent1, parent2, limit_context, accept, draw)    # (4)
```

## Steps

1. Accept only pairs of bunches of the same size, with at least two macros, so that a cut strictly inside exists.
2. Draw the cut among the `n − 1` positions strictly inside the bunches: a cut at an end would just exchange the bunches.
3. Build the two plans with `_join`.
4. Let `_crossover` choose the pair, build the two offspring, and check that they differ from the parents.
