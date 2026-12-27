# start_progress

| 🖌️ |  |
| --- | --- |
| **Source** | [`logging.py`](https://github.com/cad-polito-it/byron/blob/alpha/src/byron/logging.py) |
| **Code time** | 22-Dec-2026 12:51:10 |
| **Commit** | [`41f160a`](https://github.com/cad-polito-it/byron/commit/41f160a2e1725cbec81fea0b8efc04f7931e21a1) *feat(logging): log levels by name and transient progress bars* |
| **Doc time** | 27-Dec-2026 12:55:00 |

## Overview

Starts a new progress bar, nested in the innermost one if any; [`progress`](progress.md) and [`stop_progress`](stop_progress.md) then work on the new bar until it is stopped. Without a usable total (`None`, 0, or less than `completed`) the bar pulses and shows only the amount completed. The bar is shown only if a message at `level` would be, when it starts; a hidden bar still takes `progress` and `stop_progress`, so the caller does not need to know. A bar nested in hidden ones is indented only by the bars shown. In a notebook, or when the output is not a console (see [`setup_logger`](setup_logger.md)), the bar is not drawn: its state is logged when it starts, by `progress` at most every 10 seconds, and when it stops. The result is also a context manager that stops the bar. [`simple_ea`](../ea/simple_ea/simple_ea.md) shows the generations with it.

## Pseudocode

```text
bar ← ProgressBar(...); push it on the stack                                       # [1]
if level is not enabled: return bar (hidden)                                       # [2]
mark it shown                                                                      # [3]
if ¬draw_bars: log the state; return                                               # [4]
if there is no display: create and start a transient Rich Progress                 # [5]
indent ← two spaces for each bar shown below                                       # [6]
task ← hidden task of the display; update the display; make it visible; refresh    # [7]
return bar                                                                         # [8]
```

## Implementation

```python
def start_progress(
    description: str = '', total: float | None = None, completed: float = 0, level: int = INFO
) -> ProgressBar:
    global _progress
    # [step 1]
    bar = ProgressBar(description, total, completed, level)
    _bars.append(bar)
    # [step 2]
    if not logger.isEnabledFor(level):
        return bar
    # [step 3]
    bar._shown = True
    # [step 4]
    # NOTE[GX]: in a notebook, the state of a bar is logged instead of
    # drawn (17-dec-2026)
    if not _draw_bars:
        _log_progress(bar)
        return bar
    # [step 5]
    # a new display for each run: a stopped one cannot be reused
    if _progress is None:
        # NOTE[GX]: only in a terminal ... the bar fills the width of the terminal,
        # and a refresh thread follows its resizing and animates the spinner and
        # the time (17-dec-2026)
        # NOTE[GX]: transient, the bars disappear when the display stops, so
        # that the messages logged after a run are not printed below a stale
        # bar (21-dec-2026)
        _progress = Progress(
            SpinnerColumn(),
            TextColumn('{task.description}'),
            BarColumn(bar_width=None),
            _CountColumn(),
            TaskProgressColumn(),
            TimeElapsedColumn(),
            console=_console,
            refresh_per_second=4,
            expand=True,
            transient=True,
        )
        _progress.start()
    # [step 6]
    # without the new one
    indent = '  ' * sum(b.is_shown for b in _bars[:-1])
    # [step 7]
    # NOTE[GX]: fix, Rich's default total (100) showed for a frame; the task
    # stays hidden until its values are set (16-dec-2026)
    bar.task_id = _progress.add_task(indent + description, visible=False)
    _update_display(bar)
    _progress.update(bar.task_id, visible=True)
    _progress.refresh()
    # [step 8]
    return bar
```
