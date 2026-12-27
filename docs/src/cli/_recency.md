# _recency

| 🖌️ |  |
| --- | --- |
| **Source** | [`cli.py`](https://github.com/cad-polito-it/byron/blob/alpha/src/byron/cli.py) |
| **Code time** | 27-Dec-2026 16:03:12 |
| **Commit** | [`7494224`](https://github.com/cad-polito-it/byron/commit/7494224b9b71c142c5263060da970ba593dcb94b) *feat(python): make Byron compatible with Python 3.13* (plus uncommitted changes) |
| **Doc time** | 27-Dec-2026 16:03:12 |

## Overview

The sort key of a file, the greater the more recent: the modification time, then the generation (0 for a file of problems), then the name, so that the choice never depends on the order of the directory. Used by [`_find`](_find.md).

## Implementation

```python
def _recency(path: Path, data: dict) -> tuple[int, int, str]:
    # NOTE[GX]: break the ties of the modification time with the generation
    # and the name, so the choice never depends on the directory order
    # (24-dec-2026)
    return path.stat().st_mtime_ns, data.get('generation', 0), path.name
```
