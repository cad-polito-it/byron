# _one_cuts

Private function, defined in `src/byron/operators/macro_bunch_xovers.py`.

## Overview

Lists the legal cuts of a one-cut crossover of two bunches of any size. A cut `(P1, P2)` gives the bunches `B1[:P1] + B2[P2:]` and `B2[:P2] + B1[P1:]`: it is legal if both sizes are legal (`_is_legal_size`), and if it is neither `(0, 0)` nor `(n1, n2)`, the two cuts that just exchange the bunches. The cuts are listed in a fixed order, so a draw among them is reproducible. Used by the genetic operators `macro_bunch_one_cut_different_*`, through `_one_cut_different`.

## Pseudocode

```text
return [(P1, P2) for P1 ∈ 0..n1, P2 ∈ 0..n2                                 # (1)
        if _is_legal_size(P1 + n2 − P2) and _is_legal_size(P2 + n1 − P1)    # (1)
        and (P1, P2) ∉ {(0, 0), (n1, n2)}]                                  # (2)
```

## Steps

1. Keep the cuts that give two bunches of legal size; their sizes always sum to `n1 + n2`.
2. Drop the two cuts that just exchange the bunches.
