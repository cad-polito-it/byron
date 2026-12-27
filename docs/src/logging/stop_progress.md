# stop_progress

| 🖌️ |  |
| --- | --- |
| **Source** | [`logging.py`](https://github.com/cad-polito-it/byron/blob/alpha/src/byron/logging.py) |
| **Code time** | 22-Dec-2026 12:51:10 |
| **Commit** | [`41f160a`](https://github.com/cad-polito-it/byron/commit/41f160a2e1725cbec81fea0b8efc04f7931e21a1) *feat(logging): log levels by name and transient progress bars* |
| **Doc time** | 27-Dec-2026 12:40:00 |

## Overview

Removes the innermost progress bar, or the given one and the bars nested in it. The bars disappear from the screen, since the display is transient: the messages logged afterwards follow the last ones. Nothing happens without bars, or if the bar was already stopped. The last state of each bar shown but not drawn is always logged instead, the innermost first, and the clock of the bar is dropped. When no bar is shown any more, the display is stopped.

## Pseudocode

```text
stopped ← the innermost bar, or the given bar and those after it; return if none       # [1]
for b ∈ reversed(stopped):                                                              # [2]
    remove it from the stack                                                            # [2]
    if shown ∧ not drawn: log the last state; drop the clock                            # [3]
    if it has a task and other bars are shown: remove its task; refresh                 # [4]
if the display exists and no bar is shown: stop it                                      # [5]
```

## Implementation

```python
def stop_progress(bar: ProgressBar | None = None) -> None:
    global _progress
    # [step 1]
    if bar is None:
        stopped = _bars[-1:]
    elif bar in _bars:
        stopped = _bars[_bars.index(bar) :]
    else:
        return
    # [step 2]
    for b in reversed(stopped):
        _bars.remove(b)
        # [step 3]
        if b.is_shown and b.task_id is None:
            _log_progress(b, last=True)
            LOG_LAPSES.pop(b, None)
        # [step 4]
        if b.task_id is not None and any(o.is_shown for o in _bars):
            assert _progress is not None, f"{PARANOIA_SYSTEM_ERROR}: a progress bar is shown, but there is no display"
            _progress.remove_task(b.task_id)
            _progress.refresh()  # without it, the bar lingers until the next tick
    # [step 5]
    if _progress is not None and not any(o.is_shown for o in _bars):
        _progress.stop()
        _progress = None
```
