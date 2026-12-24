# _load

Function.

| | |
| --- | --- |
| Source | `cli.py` |
| Code last changed | `dc9183f`, 2026-12-20, version 0.8a2.dev0 (feat(cli): add the byron command to list, show and export checkpoints) |
| Page written | 2026-12-24 |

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
