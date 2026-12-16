# ProgressBar.is_shown

Property of `ProgressBar`, defined in `src/byron/logging.py`.

## Overview

Checks whether the bar is on the screen: false if its level was below the threshold of the logger when it started.

## Pseudocode

```text
return task_id ≠ None  # (1)
```

## Steps

1. Check whether the bar has a Rich task.
