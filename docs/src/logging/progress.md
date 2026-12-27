# progress

| 🖌️ |  |
| --- | --- |
| **Source** | [`logging.py`](https://github.com/cad-polito-it/byron/blob/alpha/src/byron/logging.py) |
| **Code time** | 17-Dec-2026 20:58:53 |
| **Commit** | [`1539e1b`](https://github.com/cad-polito-it/byron/commit/1539e1ba912aa82dcc489a269649a82e48aaf18b) *feat(logging): log progress in notebooks, full-width bars in terminals* |
| **Doc time** | 27-Dec-2026 12:40:00 |

## Overview

Updates the innermost progress bar; it does nothing without bars. A missing argument keeps its last value, so `progress(completed=10)` changes only the amount completed and `progress(total=100)` only the total. Without a usable total the bar pulses. If the bar shown is not drawn (in a notebook, or when the output is not a console), its state is logged instead, unless its last message is less than 10 seconds old.

## Pseudocode

```text
if there are no bars: return                                                       # [1]
bar ← the innermost; set completed and total if given                              # [2]
if the bar is drawn: _update_display(bar)                                             # [3]
elif the bar is shown: _log_progress(bar)                                          # [4]
```

## Implementation

```python
def progress(completed: float | None = None, total: float | None = None) -> None:
    # [step 1]
    if not _bars:
        return
    # [step 2]
    bar = _bars[-1]
    if completed is not None:
        bar.completed = completed
    if total is not None:
        bar.total = total
    # [step 3]
    if bar.task_id is not None:
        _update_display(bar)
    # [step 4]
    elif bar.is_shown:
        _log_progress(bar)
```
