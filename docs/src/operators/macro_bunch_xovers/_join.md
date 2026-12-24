# _join

Function.

| | |
| --- | --- |
| Source | `operators/macro_bunch_xovers.py` |
| Code last changed | `7766d17`, 2026-12-21, version 0.8a2.dev0 (feat(operators)!: replace the crossovers with macro-bunch and frame xovers) |
| Page written | 2026-12-24 |


## Overview

Builds the plan of the segments `(parent, start, end)` of two bunches: the list of `(parent, i)` for `i` in each segment, in order.

## Implementation

```python
def _join(*segments: tuple[int, int, int]) -> _Plan:
    return [(parent, i) for parent, start, end in segments for i in range(start, end)]
```
