# _best

| 🖌️ |  |
| --- | --- |
| **Source** | [`cli.py`](https://github.com/cad-polito-it/byron/blob/alpha/src/byron/cli.py) |
| **Code time** | 20-Dec-2026 22:14:30 |
| **Commit** | [`dc9183f`](https://github.com/cad-polito-it/byron/commit/dc9183f2923569cb46d550cc59f718f90e361961) *feat(cli): add the byron command to list, show and export checkpoints* |
| **Doc time** | 24-Dec-2026 10:08:27 |

## Overview

Returns the best fitness of a checkpoint, or `None` if it holds no individual. Used by [`list_checkpoints`](list_checkpoints.md).

## Implementation

```python
def _best(data: dict) -> FitnessABC | None:
    ranked = _ranked(data['individuals'])
    return ranked[0][1] if ranked else None
```
