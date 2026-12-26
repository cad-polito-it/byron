# _update_display

| 🖌️ |  |
| --- | --- |
| **Source** | [`logging.py`](https://github.com/cad-polito-it/byron/blob/alpha/src/byron/logging.py) |
| **Code time** | 17-Dec-2026 19:54:59 |
| **Commit** | [`6a2f294`](https://github.com/cad-polito-it/byron/commit/6a2f29454219c2bb6341560d87148849f2bcde81) *feat!: add frame_parameter, one counter for all the ids, fix H1-H4 and more* |
| **Doc time** | 24-Dec-2026 10:08:27 |

## Overview

Shows the total and the amount completed of a bar, if it is drawn, and redraws the display at once, without waiting for the automatic refresh of Rich, 4 times per second. For a bar without a usable total it clears the total of the Rich task by hand, since `update` takes `None` as "unchanged", so that the bar pulses.

## Pseudocode

```text
if the bar has no task: return                                                     # [1]
assert the display exists                                                          # [2]
if determinate: update completed and total                                         # [3]
else: update completed; set the total of the task to None                          # [4]
refresh                                                                            # [5]
```

## Implementation

```python
def _update_display(bar: ProgressBar) -> None:
    # [step 1]
    if bar.task_id is None:
        return
    # [step 2]
    # paranoia only
    assert _progress is not None, f"{PARANOIA_SYSTEM_ERROR}: a progress bar is shown, but there is no display"
    # [step 3]
    if bar.is_determinate:
        _progress.update(bar.task_id, completed=bar.completed, total=bar.total)
    else:
        # [step 4]
        # update() takes a total of None as "unchanged": clear it directly,
        # so that the bar pulses
        _progress.update(bar.task_id, completed=bar.completed)
        task = next(t for t in _progress.tasks if t.id == bar.task_id)
        task.total = None
    # [step 5]
    _progress.refresh()
```
