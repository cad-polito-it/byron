# reset

Function.

| | |
| --- | --- |
| Source | `logging.py` |
| Code last changed | `41f160a`, 2026-12-22, version 0.8a2.dev0 (feat(logging): log levels by name and transient progress bars) |
| Page written | 2026-12-24 |

## Overview

Removes all the progress bars and their display. It cleans up after a run that was interrupted before stopping its bars, e.g., by an exception or by the user.

## Implementation

```python
def reset() -> None:
    global _progress
    _bars.clear()
    if _progress is not None:
        _progress.stop()
        _progress = None
```
