# time_

Function.

| | |
| --- | --- |
| Source | `cli.py` |
| Code last changed | not committed, plus uncommitted changes |
| Page written | 2026-12-24 |

## Overview

The command `byron time`: shows the statistics of the evaluation times saved in a checkpoint ([`EvaluatorABC.time_stats`](../classes/evaluator/EvaluatorABC.md)).

## Implementation

```python
@app.command('time')
def time_(checkpoint: _CHECKPOINT = None) -> None:
    _saved_evaluator(checkpoint).time_stats(byron_logging._console)
```
