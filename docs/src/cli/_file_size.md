# _file_size

| 🖌️ |  |
| --- | --- |
| **Source** | [`cli.py`](https://github.com/cad-polito-it/byron/blob/alpha/src/byron/cli.py) |
| **Code time** | 27-Dec-2026 15:26:26 |
| **Commit** | [`7494224`](https://github.com/cad-polito-it/byron/commit/7494224b9b71c142c5263060da970ba593dcb94b) *feat(python): make Byron compatible with Python 3.13* (plus uncommitted changes) |
| **Doc time** | 27-Dec-2026 15:26:26 |

## Overview

Formats the size of a file as an integer with its unit (`B`, `KiB`, `MiB`, `GiB` or `TiB`), the largest unit keeping the number below 1024 once rounded.

## Implementation

```python
def _file_size(size: int) -> str:
    value = float(size)
    for unit in ('B', 'KiB', 'MiB', 'GiB'):
        # rounded, so that it never shows as '1024'
        if round(value) < 1024:
            break
        value /= 1024
    else:
        unit = 'TiB'
    return f'{value:.0f} {unit}'
```
