# _join

| 🖌️ |  |
| --- | --- |
| **Source** | [`operators/macro_bunch_xovers.py`](https://github.com/cad-polito-it/byron/blob/alpha/src/byron/operators/macro_bunch_xovers.py) |
| **Code time** | 21-Dec-2026 13:26:57 |
| **Commit** | [`7766d17`](https://github.com/cad-polito-it/byron/commit/7766d176e4bd287c18941c715d10004530121a4e) *feat(operators)!: replace the crossovers with macro-bunch and frame xovers* |
| **Doc time** | 24-Dec-2026 10:08:27 |

## Overview

Builds the plan of the segments `(parent, start, end)` of two bunches: the list of `(parent, i)` for `i` in each segment, in order.

## Implementation

```python
def _join(*segments: tuple[int, int, int]) -> _Plan:
    return [(parent, i) for parent, start, end in segments for i in range(start, end)]
```
