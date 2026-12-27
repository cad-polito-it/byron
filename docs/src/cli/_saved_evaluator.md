# _saved_evaluator

| 🖌️ |  |
| --- | --- |
| **Source** | [`cli.py`](https://github.com/cad-polito-it/byron/blob/alpha/src/byron/cli.py) |
| **Code time** | 27-Dec-2026 16:03:12 |
| **Commit** | [`7494224`](https://github.com/cad-polito-it/byron/commit/7494224b9b71c142c5263060da970ba593dcb94b) *feat(python): make Byron compatible with Python 3.13* (plus uncommitted changes) |
| **Doc time** | 27-Dec-2026 16:03:12 |

## Overview

Returns the evaluator of the statistics saved in a checkpoint (`ea_state['evaluator_stats']`), restored with `stats_from_json`; it fails if the checkpoint has none, i.e., it was not saved by a recent [`simple_ea`](../ea/simple_ea/simple_ea.md). Used by [`time_`](time_.md) and [`fitness`](fitness.md).

## Implementation

```python
def _saved_evaluator(file: Path | None) -> _SavedEvaluator:
    path, data = _load(file)
    stats = data.get('ea_state', dict()).get('evaluator_stats')
    if not stats:
        _fail(f"No statistics of the evaluator in {path}: expected a checkpoint saved by a recent simple_ea")
    evaluator = _SavedEvaluator(stats.get('name', 'Evaluator'))
    evaluator.stats_from_json(stats)
    return evaluator
```
