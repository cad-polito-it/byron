# operators

| 🖌️ |  |
| --- | --- |
| **Source** | [`cli.py`](https://github.com/cad-polito-it/byron/blob/alpha/src/byron/cli.py) |
| **Code time** | — |
| **Commit** | — *not committed* |
| **Doc time** | 24-Dec-2026 12:56:45 |

## Overview

The command `byron operators`: shows the statistics of the genetic operators saved in a checkpoint, as the table of [`operators_stats`](../status/operators_stats.md). It loads the saved statistics into the operators of the current process, so the operators known to this version of Byron are shown, with the numbers of the checkpoint; unknown names are ignored.

## Implementation

```python
@app.command('operators')
def operators(checkpoint: _CHECKPOINT = None) -> None:
    from byron.status import get_operators, operators_stats

    _, data = _load(checkpoint)
    saved = data.get('state', dict()).get('operators', dict())
    for op in get_operators():
        if op.__name__ in saved:
            op.stats.from_json(saved[op.__name__])
    operators_stats(byron_logging._console)
```
