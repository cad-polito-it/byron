# ProgressBar

| 🖌️ |  |
| --- | --- |
| **Source** | [`logging.py`](https://github.com/cad-polito-it/byron/blob/alpha/src/byron/logging.py) |
| **Code time** | 17-Dec-2026 20:58:53 |
| **Commit** | [`1539e1b`](https://github.com/cad-polito-it/byron/commit/1539e1ba912aa82dcc489a269649a82e48aaf18b) *feat(logging): log progress in notebooks, full-width bars in terminals* |
| **Doc time** | 27-Dec-2026 12:40:00 |

## Overview

A progress bar started by [`start_progress`](start_progress.md); it is also a context manager, so that leaving the `with` block stops the bar, together with the bars nested in it that are still running. Its attributes are `description`, `total` (possibly `None` or 0), `completed`, `level` (the verbosity of the bar, and the level of its messages if it is not drawn, when the bar is also the clock of [`hesitant_log`](hesitant_log.md)), `task_id` (the Rich task that draws it, `None` if hidden or logged), `start_time`, `start_completed` (the amount completed when it started) and `logged` (the seconds elapsed and the steps done at its last message with new steps, for the [trend of the speed](_log_progress.md)).

## \_\_init\_\_

Stores the description, the total, the amount completed and the level; the bar is not shown yet, and it starts now.

```python
def __init__(self, description: str, total: float | None, completed: float, level: int) -> None:
    self.description = description
    self.total = total
    self.completed = completed
    self.level = level
    self.task_id: TaskID | None = None
    self._shown = False
    self.start_time = time.monotonic()
    self.start_completed = completed
    self.logged: tuple[float, float] = (0.0, 0.0)
```

## \_\_enter\_\_

Magic method: returns the bar.

## \_\_exit\_\_

Magic method: stops the bar with [`stop_progress`](stop_progress.md).

## is\_shown

A property: whether the bar is shown, i.e., drawn or logged.

## is\_determinate

A property: whether the bar can show a percentage, i.e., it has a total that is not zero and not less than the amount completed.

```python
@property
def is_determinate(self) -> bool:
    return bool(self.total) and self.completed <= self.total
```
