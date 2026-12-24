# is_enabled_for

Function.

| | |
| --- | --- |
| Source | `logging.py` |
| Code last changed | `a20d522`, 2026-12-16, version 0.8a1.dev68 (feat!: rewrite logging on Rich, merge the EAs into simple_ea, add $stripped) |
| Page written | 2026-12-24 |

## Overview

Checks whether a message at `level` would be shown. Used to guard costly arguments of a log call.

## Implementation

```python
def is_enabled_for(level: int) -> bool:
    return logger.isEnabledFor(level)
```
