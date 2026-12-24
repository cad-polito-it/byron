# log

Function.

| | |
| --- | --- |
| Source | `logging.py` |
| Code last changed | `41f160a`, 2026-12-22, version 0.8a2.dev0 (feat(logging): log levels by name and transient progress bars) |
| Page written | 2026-12-24 |

## Overview

Logs `message % args` at a level given as a number or as a name such as `'info'`. The stack level is set to report the caller, not this function.

## Implementation

```python
def log(level: int | str, message: str, *args: object, **kwargs: Any) -> None:
    # NOTE[CC]: the level may be a name, as in `set_level` (22-dec-2026)
    if isinstance(level, str):
        level = logging.getLevelNamesMapping()[level.upper()]
    kwargs.setdefault('stacklevel', 2)  # report the caller, not this function
    logger.log(level, message, *args, **kwargs)
```
