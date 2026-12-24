# _size

Function.

| | |
| --- | --- |
| Source | `operators/macro_bunch_xovers.py` |
| Code last changed | `7766d17`, 2026-12-21, version 0.8a2.dev0 (feat(operators)!: replace the crossovers with macro-bunch and frame xovers) |
| Page written | 2026-12-24 |


## Overview

Gives the least and the greatest number of macros of a bunch, both legal (inclusive): the `SIZE` of the bunch is a half-open range, so the second bound is lowered by one.

## Implementation

```python
def _size(G, bunch) -> tuple[int, int]:
    size = G.nodes[bunch]['_selement'].SIZE
    return size[0], size[1] - 1
```
