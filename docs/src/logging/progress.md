> This file is part of [**Byron v0.8**](https://pypi.org/project/byron/)\
> Copyright ©️ 2023-26 Giovanni Squillero and Alberto Tonda\
> SPDX-License-Identifier: [Apache-2.0](https://opensource.org/license/apache-2-0/)

# progress

Function, exported as `byron.logging.progress`, defined in `src/byron/logging.py`.

## Overview

Updates the innermost progress bar, shown or hidden. A missing argument keeps its last value, so `progress(completed=10)` changes only the amount completed and `progress(total=100)` only the total. Without a usable total (None or 0) or with `completed` above it, the bar pulses and shows only the amount completed. In a terminal, the bar is redrawn at once. In a notebook, the state of a bar shown is logged, by `_log_progress`, only if its amount completed moved by 10% of the total or more, or if 60 seconds passed, since its last message (since 17-Dec-2026). Without bars, it does nothing, so a function can report its progress whether or not a bar was started.

## Pseudocode

```text
if no bar: return                                # (1)
bar ← innermost bar                               # (2)
if completed ≠ None: bar.completed ← completed    # (2)
if total ≠ None: bar.total ← total                # (2)
if not notebook_mode: _update_display(bar)        # (3)
elif bar shown and (60 s since bar.logged_time
        or |completed − logged_completed| ≥ 10% of a usable total):
    _log_progress(bar)                            # (4)
```

## Steps

1. Return if no bar is running.
2. Store the given values in the innermost bar, keeping the others.
3. In a terminal, show them, if the bar is shown.
4. In a notebook, log them if the bar is shown and the last message is at least 60 seconds old (`_LOG_LAPSE`), or if the bar has a usable total and moved by at least 10% of it (`_LOG_STEP`).
