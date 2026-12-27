# _find

| 🖌️ |  |
| --- | --- |
| **Source** | [`cli.py`](https://github.com/cad-polito-it/byron/blob/alpha/src/byron/cli.py) |
| **Code time** | 27-Dec-2026 16:03:12 |
| **Commit** | [`7494224`](https://github.com/cad-polito-it/byron/commit/7494224b9b71c142c5263060da970ba593dcb94b) *feat(python): make Byron compatible with Python 3.13* (plus uncommitted changes) |
| **Doc time** | 27-Dec-2026 16:03:12 |

## Overview

Returns the files of the current directory with one of the given formats, with their data, most recent first ([`_recency`](_recency.md)). A file is loaded ([`_read`](_read.md)) only if [`_sniff`](_sniff.md) recognizes it, and it is skipped if it can not be loaded. Used by [`list_files`](list_files.md) and [`_load`](_load.md), which so agree on the default file.

## Implementation

```python
def _find(*formats: str) -> list[tuple[Path, dict]]:
    found = [
        (p, d)
        for p in Path('.').iterdir()
        if (format_ := _sniff(p)) in formats and format_ is not None and (d := _read(p, format_)) is not None
    ]
    return sorted(found, key=lambda pd: _recency(*pd), reverse=True)
```
