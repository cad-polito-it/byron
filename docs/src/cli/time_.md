# time_

| 🖌️ |  |
| --- | --- |
| **Source** | [`cli.py`](https://github.com/cad-polito-it/byron/blob/alpha/src/byron/cli.py) |
| **Code time** | — |
| **Commit** | — *not committed* |
| **Doc time** | 24-Dec-2026 10:08:27 |

## Overview

The command `byron time`: shows the statistics of the evaluation times saved in a checkpoint ([`EvaluatorABC.time_stats`](../classes/evaluator/EvaluatorABC.md)).

## Implementation

```python
@app.command('time')
def time_(checkpoint: _CHECKPOINT = None) -> None:
    _saved_evaluator(checkpoint).time_stats(byron_logging._console)
```
