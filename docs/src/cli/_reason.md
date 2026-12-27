# _reason

| 🖌️ |  |
| --- | --- |
| **Source** | [`cli.py`](https://github.com/cad-polito-it/byron/blob/alpha/src/byron/cli.py) |
| **Code time** | 27-Dec-2026 16:03:12 |
| **Commit** | [`7494224`](https://github.com/cad-polito-it/byron/commit/7494224b9b71c142c5263060da970ba593dcb94b) *feat(python): make Byron compatible with Python 3.13* (plus uncommitted changes) |
| **Doc time** | 27-Dec-2026 16:03:12 |

## Overview

The callback of the option `--reason`: returns the value named by a prefix, e.g., `t` for `txt`, so that `-rt` is `--reason txt`.

## Implementation

```python
def _reason(value: str | None) -> str | None:
    if value is None:
        return None
    matches = [r for r in REASONS if value and r.startswith(value.lower())]
    if len(matches) != 1:
        raise typer.BadParameter(f"{value!r}: expected one of {', '.join(REASONS)}, or a prefix of one, e.g. 't'")
    return matches[0]
```
