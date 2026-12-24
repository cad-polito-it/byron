# exception

Function.

| | |
| --- | --- |
| Source | `logging.py` |
| Code last changed | `a20d522`, 2026-12-16, version 0.8a1.dev68 (feat!: rewrite logging on Rich, merge the EAs into simple_ea, add $stripped) |
| Page written | 2026-12-24 |

## Overview

Logs `message % args` at level ERROR, with the current exception and its traceback. To be called from an exception handler.

## Implementation

```python
def exception(message: str, *args: object, **kwargs: Any) -> None:
    kwargs.setdefault('stacklevel', 2)
    logger.exception(message, *args, **kwargs)
```
