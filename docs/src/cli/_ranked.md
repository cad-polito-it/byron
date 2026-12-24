# _ranked

| 🖌️ |  |
| --- | --- |
| **Source** | [`cli.py`](https://github.com/cad-polito-it/byron/blob/alpha/src/byron/cli.py) |
| **Code time** | 20-Dec-2026 22:14:30 |
| **Commit** | [`dc9183f`](https://github.com/cad-polito-it/byron/commit/dc9183f2923569cb46d550cc59f718f90e361961) *feat(cli): add the byron command to list, show and export checkpoints* |
| **Doc time** | 24-Dec-2026 10:08:27 |

## Overview

Returns the saved individuals with their fitness (rebuilt by [`fitness_from_json`](../fitness/basic/fitness_from_json.md)), ranked best first with [`_compare`](_compare.md); the sort is stable, so ties keep the order of the checkpoint. Used by [`_best`](_best.md), [`show`](show.md) and [`_select`](_select.md).

## Implementation

```python
def _ranked(individuals: list[dict]) -> list[tuple[dict, FitnessABC | None]]:
    pairs = [(i, fitness_from_json(i.get('fitness'))) for i in individuals]
    return sorted(pairs, key=cmp_to_key(lambda x, y: _compare(x[1], y[1])))
```
