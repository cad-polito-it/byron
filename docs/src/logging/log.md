# log

| 🖌️ |  |
| --- | --- |
| **Source** | [`logging.py`](https://github.com/cad-polito-it/byron/blob/alpha/src/byron/logging.py) |
| **Code time** | 22-Dec-2026 12:51:10 |
| **Commit** | [`41f160a`](https://github.com/cad-polito-it/byron/commit/41f160a2e1725cbec81fea0b8efc04f7931e21a1) *feat(logging): log levels by name and transient progress bars* |
| **Doc time** | 24-Dec-2026 10:08:27 |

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
