# _write

| 🖌️ |  |
| --- | --- |
| **Source** | [`cli.py`](https://github.com/cad-polito-it/byron/blob/alpha/src/byron/cli.py) |
| **Code time** | 27-Dec-2026 16:03:12 |
| **Commit** | [`7494224`](https://github.com/cad-polito-it/byron/commit/7494224b9b71c142c5263060da970ba593dcb94b) *feat(python): make Byron compatible with Python 3.13* (plus uncommitted changes) |
| **Doc time** | 27-Dec-2026 16:03:12 |

## Overview

Writes a text file in UTF-8, creating its directory if needed. Used by [`export`](export.md).

## Implementation

```python
def _write(file: Path, text: str) -> None:
    file.parent.mkdir(parents=True, exist_ok=True)
    # NOTE[GX]: UTF-8 whatever the locale (25-dec-2026)
    file.write_text(text, encoding='utf-8')
```
