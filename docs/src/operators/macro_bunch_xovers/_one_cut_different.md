# _one_cut_different

Private function, defined in `src/byron/operators/macro_bunch_xovers.py`.

## Overview

One-cut crossover of two compatible bunches of any size, with a cut in each: the first offspring takes the macros of the first bunch before `P1`, then those of the second from `P2` on; the second offspring takes the macros of the second bunch before `P2`, then those of the first from `P1` on. The cuts are drawn uniformly among those that give two bunches of legal size, except the two that just exchange the bunches (see `_one_cuts`); only pairs of bunches with at least one such cut are considered. `strength` is ignored. Aborts if the parents have no compatible pair of bunches with a legal cut, or if a reference cannot get a new target; an offspring equal to one of the parents is dropped by the `@genetic_operator` wrapper, which aborts the call if none is left. Used by the genetic operators `macro_bunch_one_cut_different_exact`, `_approx_1`, `_approx_2` and `_any`, which set `limit_context`.

## Pseudocode

```text
accept(n1, n2, size) ← _one_cuts(n1, n2, size) ≠ ∅                  # (1)
draw(n1, n2, size):                                                 # (2)
    P1, P2 ← choice(_one_cuts(n1, n2, size))                        # (2)
    return B1[:P1] + B2[P2:], B2[:P2] + B1[P1:]                     # (3)  as plans, with _join
return _crossover(parent1, parent2, limit_context, accept, draw)    # (4)
```

## Steps

1. Accept only pairs of bunches with at least one legal cut.
2. Draw a cut uniformly among the legal ones.
3. Build the two plans with `_join`.
4. Let `_crossover` choose the pair, build the two offspring, and check that they differ from the parents.
