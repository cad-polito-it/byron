# progress

Function, exported as `byron.logging.progress`, defined in `src/byron/logging.py`.

## Overview

Updates the innermost progress bar, shown or hidden. A missing argument keeps its last value, so `progress(completed=10)` changes only the amount completed and `progress(total=100)` only the total. Without a usable total (None or 0) or with `completed` above it, the bar pulses and shows only the amount completed. Without bars, it does nothing, so a function can report its progress whether or not a bar was started.

## Pseudocode

```text
if no bar: return                                # (1)
bar ← innermost bar                               # (2)
if completed ≠ None: bar.completed ← completed    # (2)
if total ≠ None: bar.total ← total                # (2)
_update_display(bar)                              # (3)
```

## Steps

1. Return if no bar is running.
2. Store the given values in the innermost bar, keeping the others.
3. Show them, if the bar is shown.
