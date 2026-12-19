# _CountColumn.render

Method of `_CountColumn`, defined in `src/byron/logging.py`.

## Overview

The Rich column of the amounts: `completed/total`, or only `completed` when the task has no total, i.e., the bar pulses.

## Pseudocode

```text
count ← _format_number(task.completed)                       # (1)
if task.total ≠ None: count ← count + '/' + _format_number(task.total)  # (1)
return count, styled as 'progress.download'                 # (2)
```

## Steps

1. Format the amount completed, and the total if the task has one.
2. Return it as Rich text.
