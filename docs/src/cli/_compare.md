# _compare

Function.

| | |
| --- | --- |
| Source | `cli.py` |
| Code last changed | `dc9183f`, 2026-12-20, version 0.8a2.dev0 (feat(cli): add the byron command to list, show and export checkpoints) |
| Page written | 2026-12-24 |

## Overview

Compares two fitness values for sorting, best first, `None` last: returns -1 if the first is fitter, 1 if the second is, 0 if neither. Used by [`_ranked`](_ranked.md) with `cmp_to_key`.

## Implementation

```python
def _compare(a: FitnessABC | None, b: FitnessABC | None) -> int:
    if a is None or b is None:
        return (a is None) - (b is None)
    return -1 if a > b else 1 if b > a else 0
```
