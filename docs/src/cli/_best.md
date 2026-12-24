# _best

Function.

| | |
| --- | --- |
| Source | `cli.py` |
| Code last changed | `dc9183f`, 2026-12-20, version 0.8a2.dev0 (feat(cli): add the byron command to list, show and export checkpoints) |
| Page written | 2026-12-24 |

## Overview

Returns the best fitness of a checkpoint, or `None` if it holds no individual. Used by [`list_checkpoints`](list_checkpoints.md).

## Implementation

```python
def _best(data: dict) -> FitnessABC | None:
    ranked = _ranked(data['individuals'])
    return ranked[0][1] if ranked else None
```
