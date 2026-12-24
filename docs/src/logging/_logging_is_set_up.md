# _logging_is_set_up

| 🖌️ |  |
| --- | --- |
| **Source** | [`logging.py`](https://github.com/cad-polito-it/byron/blob/alpha/src/byron/logging.py) |
| **Code time** | 19-Dec-2026 13:55:10 |
| **Commit** | [`9eeb930`](https://github.com/cad-polito-it/byron/commit/9eeb930437dd8fd236118c9178e47e8313e7c965) *feat(profiles): add profiles for notebook, debug and production* |
| **Doc time** | 24-Dec-2026 10:08:27 |

## Overview

Tells whether the application has already set up logging: it has if the root logger or the logger `byron` has a handler. Used at import time to decide whether to call [`setup_logger`](setup_logger.md).

## Implementation

```python
def _logging_is_set_up() -> bool:
    return any(logging.getLogger(name).handlers for name in ('', 'byron'))
```
