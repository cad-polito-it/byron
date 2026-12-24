# progress

| 🖌️ |  |
| --- | --- |
| **Source** | [`logging.py`](https://github.com/cad-polito-it/byron/blob/alpha/src/byron/logging.py) |
| **Code time** | 17-Dec-2026 20:58:53 |
| **Commit** | [`1539e1b`](https://github.com/cad-polito-it/byron/commit/1539e1ba912aa82dcc489a269649a82e48aaf18b) *feat(logging): log progress in notebooks, full-width bars in terminals* |
| **Doc time** | 24-Dec-2026 10:08:27 |

## Overview

Updates the innermost progress bar; it does nothing without bars. A missing argument keeps its last value, so `progress(completed=10)` changes only the amount completed and `progress(total=100)` only the total. Without a usable total the bar pulses. In a notebook, the state of a bar shown is logged instead, if it moved by 10% of the total or more, or after 60 seconds, since the last message.

## Pseudocode

```text
if there are no bars: return                                                       # [1]
bar ← the innermost; set completed and total if given                              # [2]
if ¬notebook: _update_display(bar)                                                 # [3]
elif the bar is shown ∧ (60 s passed ∨ it moved by 10% of the total): _log_progress(bar)   # [4]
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
    if not notebook_mode:
        _update_display(bar)
    # [step 4]
    elif bar.is_shown and (
        time.monotonic() - bar.logged_time >= _LOG_LAPSE
        or (
            bar.total is not None
            and bar.is_determinate
            and abs(bar.completed - bar.logged_completed) >= _LOG_STEP * bar.total
        )
    ):
        _log_progress(bar)
```
