# _CountColumn

Class.

| | |
| --- | --- |
| Source | `logging.py` |
| Code last changed | `a20d522`, 2026-12-16, version 0.8a1.dev68 (feat!: rewrite logging on Rich, merge the EAs into simple_ea, add $stripped) |
| Page written | 2026-12-24 |

## Overview

A Rich progress column that shows `completed/total`, or only `completed` when the task has no usable total. Used by the display of [`start_progress`](start_progress.md).

## render

Formats the amounts with [`_format_number`](_format_number.md), and returns them as text with the style [`progress.download`](progress.md).

```python
def render(self, task: Task) -> Text:
    count = _format_number(task.completed)
    if task.total is not None:
        count += f"/{_format_number(task.total)}"
    return Text(count, style='progress.download')
```
