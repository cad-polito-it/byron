# ProgressBar.is_determinate

Property of `ProgressBar`, defined in `src/byron/logging.py`.

## Overview

Checks whether the bar can show a percentage: true if the total is usable (neither None nor 0) and not below the amount completed.

## Pseudocode

```text
return bool(total) and completed ≤ total  # (1)
```

## Steps

1. Check the total.
