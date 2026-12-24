# _set_own_level

Function.

| | |
| --- | --- |
| Source | `logging.py` |
| Code last changed | `566f5a5`, 2026-12-19, version 0.8a1.dev70 (fix(profiles): align the profiles with their user page) |
| Page written | 2026-12-24 |

## Overview

Sets the level of the logger `byron`, unless the application did: the level belongs to Byron only while it is the one that Byron set last, in [`setup_logger`](setup_logger.md) or here. An application that set up logging, or set the level of `byron` before or after the import, keeps its level. Called by [`apply_profile`](../profiles/apply_profile.md).

## Implementation

```python
def _set_own_level(level: int) -> None:
    global _own_level
    if _own_level is None or logger.level != _own_level:
        return
    _own_level = level
    logger.setLevel(level)
```
