# _update_display

Function, defined in `src/byron/logging.py`.

## Overview

Shows the total and the amount completed of a bar on its Rich task: a regular bar with a percentage if the total is usable, a pulsing bar otherwise. Does nothing for a hidden bar. The display is redrawn at once, without waiting for its refresh thread: every call of `progress` thus updates the screen.

## Pseudocode

```text
if bar is hidden: return                                # (1)
if bar.is_determinate:                                  # (2)
    update task: completed, total                       # (2)
else:                                                   # (3)
    update task: completed;  task.total ← None          # (3)
refresh the display                                     # (4)
```

## Steps

1. Return if the bar has no task, i.e., it is hidden.
2. With a usable total, update both values of the task.
3. Otherwise update the amount completed and clear the total directly on the task, because `Progress.update` takes a total of None as "unchanged"; Rich then pulses the bar and hides the percentage.
4. Redraw the display at once; the refresh thread, four times a second, moves the spinner and the elapsed time and follows the resizing of the terminal.
