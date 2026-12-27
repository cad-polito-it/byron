# _extension

| 🖌️ |  |
| --- | --- |
| **Source** | [`cli.py`](https://github.com/cad-polito-it/byron/blob/alpha/src/byron/cli.py) |
| **Code time** | 27-Dec-2026 16:03:12 |
| **Commit** | [`7494224`](https://github.com/cad-polito-it/byron/commit/7494224b9b71c142c5263060da970ba593dcb94b) *feat(python): make Byron compatible with Python 3.13* (plus uncommitted changes) |
| **Doc time** | 27-Dec-2026 16:03:12 |

## Overview

Returns the extension of the programs, with the dot: that of the evaluated file, saved with each problem, or that of the evaluator ([`EvaluatorABC.extension`](../classes/evaluator/EvaluatorABC.md)), saved in a checkpoint; `.txt` if it is not known. Used by [`export`](export.md).

## Implementation

```python
def _extension(data: dict, individual: dict) -> str:
    # a problem holds the name of the file, a checkpoint the extension
    known = Path(individual.get('file', '')).suffix
    return known or data.get('ea_state', dict()).get('evaluator_stats', dict()).get('extension') or '.txt'
```
