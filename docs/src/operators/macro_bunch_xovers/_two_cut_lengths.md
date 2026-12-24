# _two_cut_lengths

| 🖌️ |  |
| --- | --- |
| **Source** | [`operators/macro_bunch_xovers.py`](https://github.com/cad-polito-it/byron/blob/alpha/src/byron/operators/macro_bunch_xovers.py) |
| **Code time** | 21-Dec-2026 13:26:57 |
| **Commit** | [`7766d17`](https://github.com/cad-polito-it/byron/commit/7766d176e4bd287c18941c715d10004530121a4e) *feat(operators)!: replace the crossovers with macro-bunch and frame xovers* |
| **Doc time** | 24-Dec-2026 10:08:27 |

## Overview

Lists the legal lengths of the segments of a two-cut crossover, weighted. Each item is `(L1, L2, weight)`: exchanging a segment of `L1` macros of the first bunch with one of `L2` macros of the second gives two bunches of legal size, and the two segments can be placed in `weight = (n1 − L1 + 1) · (n2 − L2 + 1)` ways. Drawing the lengths with these weights, then the places uniformly, makes all the legal cuts equally likely. Exchanging the whole bunches is excluded. Used by [`_two_cut`](_two_cut.md).

## Implementation

```python
def _two_cut_lengths(n1, n2, size) -> list[tuple[int, int, int]]:
    return [
        (length1, length2, (n1 - length1 + 1) * (n2 - length2 + 1))
        for length1 in range(1, n1 + 1)
        for length2 in range(1, n2 + 1)
        if _is_legal_size(n1 - length1 + length2, size)
        and _is_legal_size(n2 - length2 + length1, size)
        and (length1, length2) != (n1, n2)
    ]
```
