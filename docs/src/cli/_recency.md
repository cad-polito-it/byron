# _recency

| 🖌️ |  |
| --- | --- |
| **Source** | [`cli.py`](https://github.com/cad-polito-it/byron/blob/alpha/src/byron/cli.py) |
| **Code time** | — |
| **Commit** | — *not committed* |
| **Doc time** | 24-Dec-2026 12:55:07 |

## Overview

Returns the sort key of a checkpoint, the greater the more recent: the modification time in nanoseconds, then the generation, then the file name. The last two break the ties of the first, so the choice of [`_resolve`](_resolve.md) and of `byron list` never depends on the order of the directory.

## Implementation

```python
def _recency(path: Path, data: dict) -> tuple[int, int, str]:
    # NOTE[GX]: break the ties of the modification time with the generation
    # and the name, so the choice never depends on the directory order
    # (24-dec-2026)
    return path.stat().st_mtime_ns, data['generation'], path.name
```
