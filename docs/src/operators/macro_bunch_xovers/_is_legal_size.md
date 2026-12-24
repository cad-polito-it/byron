# _is_legal_size

Function.

| | |
| --- | --- |
| Source | `operators/macro_bunch_xovers.py` |
| Code last changed | `7766d17`, 2026-12-21, version 0.8a2.dev0 (feat(operators)!: replace the crossovers with macro-bunch and frame xovers) |
| Page written | 2026-12-24 |


## Overview

Tells whether a bunch may hold `n` macros: `size` is the inclusive range given by [`_size`](_size.md).

## Implementation

```python
def _is_legal_size(n: int, size: tuple[int, int]) -> bool:
    return size[0] <= n <= size[1]
```
