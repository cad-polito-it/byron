# _open

| 🖌️ |  |
| --- | --- |
| **Source** | [`classes/jsonable.py`](https://github.com/cad-polito-it/byron/blob/alpha/src/byron/classes/jsonable.py) |
| **Code time** | 19-Dec-2026 10:07:31 |
| **Commit** | [`f2809cb`](https://github.com/cad-polito-it/byron/commit/f2809cb94e8c306a05d4d4b1978b82c04d74bbc1) *style: annotate src and examples with types* |
| **Doc time** | 24-Dec-2026 10:08:27 |

## Overview

Opens a text file, UTF-8, possibly compressed with gzip (in text mode, `mode + 't'`), as a file object of either kind. Used by [`Jsonable.save_status`](Jsonable.md) and `load_status`.

## Implementation

```python
def _open(filepath: Path, mode: str, *, compressed: bool) -> Any:
    if compressed:
        return gzip.open(filepath, mode + 't', encoding='utf-8')
    return open(filepath, mode, encoding='utf-8')
```
