# _ranked

Function.

| | |
| --- | --- |
| Source | `cli.py` |
| Code last changed | `dc9183f`, 2026-12-20, version 0.8a2.dev0 (feat(cli): add the byron command to list, show and export checkpoints) |
| Page written | 2026-12-24 |

## Overview

Returns the saved individuals with their fitness (rebuilt by [`fitness_from_json`](../fitness/basic/fitness_from_json.md)), ranked best first with [`_compare`](_compare.md); the sort is stable, so ties keep the order of the checkpoint. Used by [`_best`](_best.md), [`show`](show.md) and [`_select`](_select.md).

## Implementation

```python
def _ranked(individuals: list[dict]) -> list[tuple[dict, FitnessABC | None]]:
    pairs = [(i, fitness_from_json(i.get('fitness'))) for i in individuals]
    return sorted(pairs, key=cmp_to_key(lambda x, y: _compare(x[1], y[1])))
```
