# _clip

| 🖌️ |  |
| --- | --- |
| **Source** | [`classes/problems.py`](https://github.com/cad-polito-it/byron/blob/alpha/src/byron/classes/problems.py) |
| **Code time** | 27-Dec-2026 14:47:20 |
| **Commit** | not committed yet |
| **Doc time** | 27-Dec-2026 14:47:20 |

## Overview

Cuts a text longer than `_MAX_TEXT` (100,000 characters), saying how much is missing, so that an evaluation that never stops writing does not fill the file of the problems.

## Implementation

```python
def _clip(text: str) -> str:
    if len(text) <= _MAX_TEXT:
        return text
    return text[:_MAX_TEXT] + f"\n[... {len(text) - _MAX_TEXT} more characters]"
```
