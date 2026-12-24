# _set_own_level

Function.

| | |
| --- | --- |
| Source | `logging.py` |
| Code last changed | `2d7f89f`, 2026-12-24, version 0.8a2.dev0 (feat(logging): deprecate byron.logger.setLevel in favor of set_level) |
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
    _set_threshold(logger, level)
```
