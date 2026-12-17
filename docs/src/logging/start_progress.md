# start_progress

Function, exported as `byron.logging.start_progress`, defined in `src/byron/logging.py`.

## Overview

Starts a new progress bar. If another bar is running, the new one is nested inside it and becomes the target of `progress` and `stop_progress` until it is stopped; so a function can start a bar without knowing whether its caller did. The bar has a verbosity, `level` (INFO by default): it is shown only if a message at that level would be, when it starts; a hidden bar still takes `progress` and `stop_progress`. All the bars shown share one Rich display and the console of the logger, in a notebook too, so messages, warnings and prints scroll above them. The display has no refresh thread: it is redrawn whenever a bar changes. Returns a `ProgressBar`, which is also a context manager that stops it.

## Pseudocode

```text
bar ← ProgressBar(None, total, completed);  push bar on the stack      # (1)
if not logger.isEnabledFor(level): return bar                          # (2)
if no display: create a Rich Progress on the console and start it      # (3)
bar.task_id ← add a hidden task, indented by the number of bars shown  # (4)
_update_display(bar);  show the task;  refresh;  return bar            # (5)
```

## Steps

1. Create the bar, still hidden, and push it on the stack of bars.
2. If a message at `level` would be dropped, return the bar hidden.
3. Without a display, create a new Rich `Progress` (spinner, description, bar, count, percentage, elapsed time) on the shared console, with `auto_refresh=False`, and start it: a refresh thread misbehaves in notebooks, so the bars are redrawn only when they change (since 17-Dec-2026). A new display each time, because a stopped display cannot be reused in Jupyter.
4. Add a Rich task for the bar, indenting the description by two spaces for each bar shown; hidden bars do not count. The task is invisible at first, so that no refresh can show Rich's default total, 100.
5. Set the total, or a pulsing bar without a usable total (see `_update_display`), make the task visible, redraw the display, and return the bar.
