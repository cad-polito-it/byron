# reset

| 🖌️ |  |
| --- | --- |
| **Source** | [`logging.py`](https://github.com/cad-polito-it/byron/blob/alpha/src/byron/logging.py) |
| **Code time** | 22-Dec-2026 12:51:10 |
| **Commit** | [`41f160a`](https://github.com/cad-polito-it/byron/commit/41f160a2e1725cbec81fea0b8efc04f7931e21a1) *feat(logging): log levels by name and transient progress bars* |
| **Doc time** | 27-Dec-2026 12:40:00 |

## Overview

Removes all the progress bars and their display. It cleans up after a run that was interrupted before stopping its bars, e.g., by an exception or by the user. It also drops the clocks of the bars that are logged instead of drawn.

## Implementation

```python
def reset() -> None:
    global _progress
    for bar in _bars:
        LOG_LAPSES.pop(bar, None)  # the clock of a bar logged
    _bars.clear()
    if _progress is not None:
        _progress.stop()
        _progress = None
```
