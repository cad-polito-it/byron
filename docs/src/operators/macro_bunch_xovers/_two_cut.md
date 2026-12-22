# _two_cut

Private function, defined in `src/byron/operators/macro_bunch_xovers.py`.

## Overview

Two-cut crossover of two compatible bunches of any size, which exchanges a middle segment of each: with cuts `P11 < P12` in the first bunch and `P21 < P22` in the second, the first offspring takes `B1[:P11] + B2[P21:P22] + B1[P12:]`, and the second `B2[:P21] + B1[P11:P12] + B2[P22:]`. Both segments are non-empty. The cuts are drawn uniformly among those that give two bunches of legal size, except those that exchange the whole bunches; only pairs of bunches with at least one such cut are considered. `strength` is ignored. Aborts if the parents have no compatible pair of bunches with a legal cut, or if a reference cannot get a new target; an offspring equal to one of the parents is dropped by the `@genetic_operator` wrapper, which aborts the call if none is left. Used by the genetic operators `macro_bunch_two_cut_exact`, `_approx_1`, `_approx_2` and `_any`, which set `limit_context`.

## Pseudocode

```text
accept(n1, n2, size) ← _two_cut_lengths(n1, n2, size) ≠ ∅           # (1)
draw(n1, n2, size):                                                 # (2)
    lengths ← _two_cut_lengths(n1, n2, size)                        # (2)
    L1, L2 ← draw an item of lengths, with its weight               # (2)
    P11 ← random_int(0, n1 − L1 + 1);  P12 ← P11 + L1               # (3)
    P21 ← random_int(0, n2 − L2 + 1);  P22 ← P21 + L2               # (3)
    return B1[:P11] + B2[P21:P22] + B1[P12:],                       # (4)  as plans, with _join
           B2[:P21] + B1[P11:P12] + B2[P22:]                        # (4)
return _crossover(parent1, parent2, limit_context, accept, draw)    # (5)
```

## Steps

1. Accept only pairs of bunches with at least one legal pair of segments.
2. Draw the lengths of the two segments, each pair of lengths with a weight equal to the number of ways the segments can be placed (see `_two_cut_lengths`). The draw is an integer in `[0, total)`, walked down the list, so no floating-point weights are involved.
3. Place each segment uniformly in its bunch: all the legal quadruples of cuts are equally likely, and the draw takes `O(n1 · n2)` steps instead of enumerating `O(n1² · n2²)` quadruples.
4. Build the two plans with `_join`. The specification of the user wrote "the macros from B1 from P22" for the end of the second offspring; it is read as `B2[P22:]`, the only reading that keeps every macro once.
5. Let `_crossover` choose the pair, build the two offspring, and check that they differ from the parents.
