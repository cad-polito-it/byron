> This file is part of [**Byron v0.8**](https://pypi.org/project/byron/)\
> Copyright ©️ 2023-26 Giovanni Squillero and Alberto Tonda\
> SPDX-License-Identifier: [Apache-2.0](https://opensource.org/license/apache-2-0/)

# ProgressBar.__init__

Method of `ProgressBar`, defined in `src/byron/logging.py`.

## Overview

Holds the state of a bar: its description, the last total and amount completed given to `start_progress` and `progress`, and its level. A new bar is hidden and has no Rich task; `start_progress` shows it. It also records when it started and, for a notebook, the time and the amount completed of its last message (since 17-Dec-2026).

## Pseudocode

```text
self.description, self.total, self.completed, self.level ← arguments  # (1)
self.task_id ← None;  self._shown ← False                              # (2)
self.start_time ← self.logged_time ← time.monotonic()                  # (3)
self.logged_completed ← completed                                      # (3)
```

## Steps

1. Store the values.
2. The bar is hidden, without a Rich task.
3. Record the start; in a notebook, `start_progress` logs this state at once.
