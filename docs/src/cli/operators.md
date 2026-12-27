# operators

| 🖌️ |  |
| --- | --- |
| **Source** | [`cli.py`](https://github.com/cad-polito-it/byron/blob/alpha/src/byron/cli.py) |
| **Code time** | 27-Dec-2026 16:03:12 |
| **Commit** | [`7494224`](https://github.com/cad-polito-it/byron/commit/7494224b9b71c142c5263060da970ba593dcb94b) *feat(python): make Byron compatible with Python 3.13* (plus uncommitted changes) |
| **Doc time** | 27-Dec-2026 16:03:12 |

## Overview

`byron checkpoint --operators`: shows the statistics of the genetic operators saved in a checkpoint, as the table of [`operators_stats`](../status/operators_stats.md). It loads the saved statistics into the operators of the current process, so the operators known to this version of Byron are shown, with the numbers of the checkpoint; unknown operators are ignored.

## Implementation

```python
def operators(file: Path | None = None) -> None:
    from byron.registry import match_operators
    from byron.status import get_operators, operators_stats

    _, data = _load(file)
    saved = data.get('state', dict()).get('operators', dict())
    for key, op in match_operators(saved, get_operators()).items():
        op.stats.from_json(saved[key])
    operators_stats(byron_logging._console)
```
