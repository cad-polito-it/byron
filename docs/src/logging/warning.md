# warning

Function.

| | |
| --- | --- |
| Source | `logging.py` |
| Code last changed | `a20d522`, 2026-12-16, version 0.8a1.dev68 (feat!: rewrite logging on Rich, merge the EAs into simple_ea, add $stripped) |
| Page written | 2026-12-24 |

## Overview

Logs `message % args` at level WARNING on the logger `byron`. The stack level is set to report the caller, not this function. The arguments are formatted only if the message is shown, so costly ones are guarded with [`is_enabled_for`](is_enabled_for.md).

## Implementation

```python
def warning(message: str, *args: object, **kwargs: Any) -> None:
    kwargs.setdefault('stacklevel', 2)
    logger.warning(message, *args, **kwargs)
```
