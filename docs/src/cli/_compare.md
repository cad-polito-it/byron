# _compare

| 🖌️ |  |
| --- | --- |
| **Source** | [`cli.py`](https://github.com/cad-polito-it/byron/blob/alpha/src/byron/cli.py) |
| **Code time** | 20-Dec-2026 22:14:30 |
| **Commit** | [`dc9183f`](https://github.com/cad-polito-it/byron/commit/dc9183f2923569cb46d550cc59f718f90e361961) *feat(cli): add the byron command to list, show and export checkpoints* |
| **Doc time** | 24-Dec-2026 10:08:27 |

## Overview

Compares two fitness values for sorting, best first, `None` last: returns -1 if the first is fitter, 1 if the second is, 0 if neither. Used by [`_ranked`](_ranked.md) with `cmp_to_key`.

## Implementation

```python
def _compare(a: FitnessABC | None, b: FitnessABC | None) -> int:
    if a is None or b is None:
        return (a is None) - (b is None)
    return -1 if a > b else 1 if b > a else 0
```
