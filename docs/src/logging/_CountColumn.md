# _CountColumn

| 🖌️ |  |
| --- | --- |
| **Source** | [`logging.py`](https://github.com/cad-polito-it/byron/blob/alpha/src/byron/logging.py) |
| **Code time** | 24-Dec-2026 12:56:41 |
| **Commit** | [`ff19574`](https://github.com/cad-polito-it/byron/commit/ff19574a683a44e6d08eaf9677da57b21986619f) *style(src): annotate and document the code, and keep the earlier fixes* |
| **Doc time** | 24-Dec-2026 13:35:13 |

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
