# _saved_evaluator

| 🖌️ |  |
| --- | --- |
| **Source** | [`cli.py`](https://github.com/cad-polito-it/byron/blob/alpha/src/byron/cli.py) |
| **Code time** | — |
| **Commit** | — *not committed* |
| **Doc time** | 24-Dec-2026 10:08:27 |

## Overview

Returns the evaluator of the statistics saved in a checkpoint (`ea_state['evaluator_stats']`), restored with `stats_from_json`; it fails if the checkpoint has none, i.e., it was not saved by a recent [`simple_ea`](../ea/simple_ea/simple_ea.md). Used by [`time_`](time_.md) and [`fitness`](fitness.md).

## Implementation

```python
def _saved_evaluator(checkpoint: str | None) -> _SavedEvaluator:
    path, data = _load(checkpoint)
    stats = data.get('ea_state', dict()).get('evaluator_stats')
    if not stats:
        _fail(f"No statistics of the evaluator in {path}: expected a checkpoint saved by a recent simple_ea")
    evaluator = _SavedEvaluator(stats.get('name', 'Evaluator'))
    evaluator.stats_from_json(stats)
    return evaluator
```
