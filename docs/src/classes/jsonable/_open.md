# _open

Function.

| | |
| --- | --- |
| Source | `classes/jsonable.py` |
| Code last changed | `f2809cb`, 2026-12-19, version 0.8a1.dev68 (style: annotate src and examples with types) |
| Page written | 2026-12-24 |

## Overview

Opens a text file, UTF-8, possibly compressed with gzip (in text mode, `mode + 't'`), as a file object of either kind. Used by [`Jsonable.save_status`](Jsonable.md) and `load_status`.

## Implementation

```python
def _open(filepath: Path, mode: str, *, compressed: bool) -> Any:
    if compressed:
        return gzip.open(filepath, mode + 't', encoding='utf-8')
    return open(filepath, mode, encoding='utf-8')
```
