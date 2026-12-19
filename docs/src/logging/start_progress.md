> This file is part of [**Byron v0.8**](https://pypi.org/project/byron/)\
> Copyright ©️ 2023-26 Giovanni Squillero and Alberto Tonda\
> SPDX-License-Identifier: [Apache-2.0](https://opensource.org/license/apache-2-0/)

# start_progress

Function, exported as `byron.logging.start_progress`, defined in `src/byron/logging.py`.

## Overview

Starts a new progress bar. If another bar is running, the new one is nested inside it and becomes the target of `progress` and `stop_progress` until it is stopped; so a function can start a bar without knowing whether its caller did. The bar has a verbosity, `level` (INFO by default): it is shown only if a message at that level would be, when it starts; a hidden bar still takes `progress` and `stop_progress`. In a terminal, all the bars shown share one Rich display and the console of the logger, so messages, warnings and prints scroll above them. The display fills the width of the terminal, follows its resizing, and is also redrawn at once whenever a bar changes. In a notebook, the bars are not drawn: their state is logged at `level` when they start and stop, and by `progress` (since 17-Dec-2026). Returns a `ProgressBar`, which is also a context manager that stops it.

## Pseudocode

```text
bar ← ProgressBar(description, total, completed, level);  push it  # (1)
if not logger.isEnabledFor(level): return bar                          # (2)
bar._shown ← True                                                      # (2)
if notebook_mode: _log_progress(bar, 'started');  return bar           # (2)
if no display: create a Rich Progress on the console and start it      # (3)
bar.task_id ← add a hidden task, indented by the other bars shown      # (4)
_update_display(bar);  show the task;  refresh;  return bar            # (5)
```

## Steps

1. Create the bar, still hidden, and push it on the stack of bars.
2. If a message at `level` would be dropped, return the bar hidden. Otherwise mark it shown; in a notebook, log its state, as 'started', and return it.
3. Without a display, create a new Rich `Progress` (spinner, description, bar, count, percentage, elapsed time) on the shared console, as wide as the terminal (`expand=True`, a bar without a fixed width), with a refresh thread four times a second, which follows the resizing of the terminal and animates the spinner and the elapsed time (since 17-Dec-2026; the bars are not drawn in a notebook, where the thread misbehaved), and start it. A new display each time, because a stopped display cannot be restarted.
4. Add a Rich task for the bar, indenting the description by two spaces for each other bar shown; hidden bars do not count. The task is invisible at first, so that no refresh can show Rich's default total, 100.
5. Set the total, or a pulsing bar without a usable total (see `_update_display`), make the task visible, redraw the display, and return the bar.
