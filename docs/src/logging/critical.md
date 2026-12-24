# critical

| 🖌️ |  |
| --- | --- |
| **Source** | [`logging.py`](https://github.com/cad-polito-it/byron/blob/alpha/src/byron/logging.py) |
| **Code time** | 16-Dec-2026 19:20:37 |
| **Commit** | [`a20d522`](https://github.com/cad-polito-it/byron/commit/a20d522a6ba9ff1dae1489b240f292731f18878f) *feat!: rewrite logging on Rich, merge the EAs into simple_ea, add $stripped* |
| **Doc time** | 24-Dec-2026 10:08:27 |

## Overview

Logs `message % args` at level CRITICAL on the logger `byron`. The stack level is set to report the caller, not this function. The arguments are formatted only if the message is shown, so costly ones are guarded with [`is_enabled_for`](is_enabled_for.md).

## Implementation

```python
def critical(message: str, *args: object, **kwargs: Any) -> None:
    kwargs.setdefault('stacklevel', 2)
    logger.critical(message, *args, **kwargs)
```
