# time_

| 🖌️ |  |
| --- | --- |
| **Source** | [`cli.py`](https://github.com/cad-polito-it/byron/blob/alpha/src/byron/cli.py) |
| **Code time** | 27-Dec-2026 16:03:12 |
| **Commit** | [`7494224`](https://github.com/cad-polito-it/byron/commit/7494224b9b71c142c5263060da970ba593dcb94b) *feat(python): make Byron compatible with Python 3.13* (plus uncommitted changes) |
| **Doc time** | 27-Dec-2026 16:03:12 |

## Overview

`byron checkpoint --time`: shows the statistics of the evaluation times saved in a checkpoint ([`EvaluatorABC.time_stats`](../classes/evaluator/EvaluatorABC.md)).

## Implementation

```python
def time_(file: Path | None = None) -> None:
    _saved_evaluator(file).time_stats(byron_logging._console)
```
