# _one_cuts

Function.

| | |
| --- | --- |
| Source | `operators/macro_bunch_xovers.py` |
| Code last changed | `7766d17`, 2026-12-21, version 0.8a2.dev0 (feat(operators)!: replace the crossovers with macro-bunch and frame xovers) |
| Page written | 2026-12-24 |


## Overview

Lists the legal cuts of a one-cut crossover of two bunches of any size. A cut `(P1, P2)` gives the bunches `B1[:P1] + B2[P2:]` and `B2[:P2] + B1[P1:]`; it is legal if both sizes are legal and it is not one of the two cuts that just exchange the bunches, `(0, 0)` and `(n1, n2)`. Used by [`_one_cut_different`](_one_cut_different.md).

## Implementation

```python
def _one_cuts(n1, n2, size) -> list[tuple[int, int]]:
    return [
        (cut1, cut2)
        for cut1 in range(n1 + 1)
        for cut2 in range(n2 + 1)
        if _is_legal_size(cut1 + n2 - cut2, size)
        and _is_legal_size(cut2 + n1 - cut1, size)
        and (cut1, cut2) not in ((0, 0), (n1, n2))
    ]
```
