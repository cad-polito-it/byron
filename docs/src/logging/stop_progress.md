# stop_progress

Function, exported as `byron.logging.stop_progress`, defined in `src/byron/logging.py`.

## Overview

Removes the innermost progress bar, or the given bar together with the bars nested in it, e.g., those a callee left running. The bars disappear from the screen, since the display is transient (since 21-Dec-2026), and the display stops, so the messages logged afterwards follow the last ones. In a notebook, the last state of each bar shown is logged as 'ended', the innermost first (since 17-Dec-2026). Does nothing without bars, or if the given bar was already stopped.

## Pseudocode

```text
stopped ← [innermost] if bar is None else bar and the bars after it  # (1)
if bar given and not running: return                                 # (1)
for b in reversed(stopped):                                          # (2)
    pop b                                                            # (2)
    if notebook_mode and b shown: _log_progress(b, 'ended')          # (2)
    if b shown and other bars shown: remove its task, refresh       # (2)
if display and no bar shown: stop the display, drop it              # (3)
```

## Steps

1. Pick the bars to stop: the innermost one, or the given bar and all the bars nested in it; return if the given bar is not running.
2. Stop them from the innermost: drop each one from the stack; in a notebook, log its state if it is shown; in a terminal, if it is shown while another bar is shown, remove its task and refresh at once, or it would linger until the next refresh.
3. When no bar shown remains, stop the Rich display, which erases the last bar, and forget it, so the next bar shown starts a new one.
