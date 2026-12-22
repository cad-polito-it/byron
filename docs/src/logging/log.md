# log

Function, exported as `byron.logging.log`, defined in `src/byron/logging.py`.

## Overview

Logs `message % args` at `level`, a number or a name such as `'info'` (since 22-Dec-2026, as in `set_level`), on the logger `'byron'`, as the function `log` of the standard `logging`. The formatting is deferred: pass the values as arguments, not in an f-string.

## Pseudocode

```text
kwargs.stacklevel ← kwargs.stacklevel or 2   # (1)
logger.log(level, message, *args, **kwargs)  # (2)
```

## Steps

1. Unless the caller sets it, set `stacklevel` to 2, so that the record names the caller and not this function.
2. Pass the message to the logger; while a progress bar is shown, Rich prints it above the bars.
