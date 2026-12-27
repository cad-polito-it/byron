# _check_targets

| 🖌️ |  |
| --- | --- |
| **Source** | [`cli.py`](https://github.com/cad-polito-it/byron/blob/alpha/src/byron/cli.py) |
| **Code time** | 27-Dec-2026 16:03:12 |
| **Commit** | [`7494224`](https://github.com/cad-polito-it/byron/commit/7494224b9b71c142c5263060da970ba593dcb94b) *feat(python): make Byron compatible with Python 3.13* (plus uncommitted changes) |
| **Doc time** | 27-Dec-2026 16:03:12 |

## Overview

Fails if two of the files to write are the same, or if one exists and `force` is false. Used by [`export`](export.md) and [`export_image`](export_image.md) before writing anything.

## Implementation

```python
def _check_targets(targets: list[Path], force: bool) -> None:
    if len(set(targets)) < len(targets):
        _fail(f"The same file for several individuals: {targets[0]}: expected '%d' in '--output'")
    existing = [t for t in targets if t.exists()]
    if existing and not force:
        _fail(f"File already exists: {existing[0]}: expected a new one — pass '--force' to overwrite it")
```
