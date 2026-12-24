# _size

| 🖌️ |  |
| --- | --- |
| **Source** | [`operators/macro_bunch_xovers.py`](https://github.com/cad-polito-it/byron/blob/alpha/src/byron/operators/macro_bunch_xovers.py) |
| **Code time** | 21-Dec-2026 13:26:57 |
| **Commit** | [`7766d17`](https://github.com/cad-polito-it/byron/commit/7766d176e4bd287c18941c715d10004530121a4e) *feat(operators)!: replace the crossovers with macro-bunch and frame xovers* |
| **Doc time** | 24-Dec-2026 10:08:27 |

## Overview

Gives the least and the greatest number of macros of a bunch, both legal (inclusive): the `SIZE` of the bunch is a half-open range, so the second bound is lowered by one.

## Implementation

```python
def _size(G, bunch) -> tuple[int, int]:
    size = G.nodes[bunch]['_selement'].SIZE
    return size[0], size[1] - 1
```
