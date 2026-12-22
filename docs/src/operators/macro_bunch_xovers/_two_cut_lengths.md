# _two_cut_lengths

Private function, defined in `src/byron/operators/macro_bunch_xovers.py`.

## Overview

Lists the legal lengths of the two segments of a two-cut crossover, with their weights. Each item is `(L1, L2, weight)`: exchanging a segment of `L1` macros of the first bunch with one of `L2` macros of the second gives two bunches of legal size (`_is_legal_size`), and the two segments can be placed in `weight = (n1 − L1 + 1)(n2 − L2 + 1)` ways. Drawing the lengths with these weights, then the places uniformly, makes all the legal cuts equally likely. Both segments are non-empty, and exchanging the whole bunches is excluded. Used by the genetic operators `macro_bunch_two_cut_*`, through `_two_cut`.

## Pseudocode

```text
return [(L1, L2, (n1 − L1 + 1)(n2 − L2 + 1)) for L1 ∈ 1..n1, L2 ∈ 1..n2     # (1)
        if _is_legal_size(n1 − L1 + L2) and _is_legal_size(n2 − L2 + L1)    # (1)
        and (L1, L2) ≠ (n1, n2)]                                            # (2)
```

## Steps

1. Keep the pairs of lengths that give two bunches of legal size, with the number of placements of the two segments.
2. Drop the exchange of the whole bunches.
