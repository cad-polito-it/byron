# _load

| 🖌️ |  |
| --- | --- |
| **Source** | [`cli.py`](https://github.com/cad-polito-it/byron/blob/alpha/src/byron/cli.py) |
| **Code time** | 20-Dec-2026 22:14:30 |
| **Commit** | [`dc9183f`](https://github.com/cad-polito-it/byron/commit/dc9183f2923569cb46d550cc59f718f90e361961) *feat(cli): add the byron command to list, show and export checkpoints* |
| **Doc time** | 24-Dec-2026 10:08:27 |

## Overview

Returns the file and the data of a checkpoint, or fails: it resolves the name with `_resolve`, checks that the file exists and that it is a Byron checkpoint ([`_read`](_read.md)). Used by the commands that read a checkpoint.

## Implementation

```python
def _load(checkpoint: str | None) -> tuple[Path, dict]:
    path = _resolve(checkpoint)
    if not path.exists():
        _fail(f"No such file {path}: expected a checkpoint")
    data = _read(path)
    if data is None:
        _fail(f"Not a Byron checkpoint: {path}: expected format {POPULATION_FORMAT!r}")
    assert data is not None
    return path, data
```
