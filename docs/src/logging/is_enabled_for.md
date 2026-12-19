# is_enabled_for

Function, exported as `byron.logging.is_enabled_for`, defined in `src/byron/logging.py`.

## Overview

Checks whether a message at `level` would be shown, as `logging.Logger.isEnabledFor`; use it to skip costly arguments.

## Pseudocode

```text
return logger.isEnabledFor(level)  # (1)
```

## Steps

1. Ask the logger `'byron'`.
