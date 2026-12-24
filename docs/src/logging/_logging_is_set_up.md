# _logging_is_set_up

Function.

| | |
| --- | --- |
| Source | `logging.py` |
| Code last changed | `9eeb930`, 2026-12-19, version 0.8a1.dev68 (feat(profiles): add profiles for notebook, debug and production) |
| Page written | 2026-12-24 |

## Overview

Tells whether the application has already set up logging: it has if the root logger or the logger `byron` has a handler. Used at import time to decide whether to call [`setup_logger`](setup_logger.md).

## Implementation

```python
def _logging_is_set_up() -> bool:
    return any(logging.getLogger(name).handlers for name in ('', 'byron'))
```
