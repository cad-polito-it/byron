# _is_legal_size

| 🖌️ |  |
| --- | --- |
| **Source** | [`operators/macro_bunch_xovers.py`](https://github.com/cad-polito-it/byron/blob/alpha/src/byron/operators/macro_bunch_xovers.py) |
| **Code time** | 21-Dec-2026 13:26:57 |
| **Commit** | [`7766d17`](https://github.com/cad-polito-it/byron/commit/7766d176e4bd287c18941c715d10004530121a4e) *feat(operators)!: replace the crossovers with macro-bunch and frame xovers* |
| **Doc time** | 24-Dec-2026 10:08:27 |

## Overview

Tells whether a bunch may hold `n` macros: `size` is the inclusive range given by [`_size`](_size.md).

## Implementation

```python
def _is_legal_size(n: int, size: tuple[int, int]) -> bool:
    return size[0] <= n <= size[1]
```
