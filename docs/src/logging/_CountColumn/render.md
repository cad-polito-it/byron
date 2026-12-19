> This file is part of [**Byron v0.8**](https://pypi.org/project/byron/)\
> Copyright ©️ 2023-26 Giovanni Squillero and Alberto Tonda\
> SPDX-License-Identifier: [Apache-2.0](https://opensource.org/license/apache-2-0/)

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
