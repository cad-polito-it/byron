# ProgressBar.__init__

Method of `ProgressBar`, defined in `src/byron/logging.py`.

## Overview

Holds the Rich task of a bar, None while the bar is hidden, with the last total and amount completed given to `start_progress` and `progress`.

## Pseudocode

```text
self.task_id, self.total, self.completed ← task_id, total, completed  # (1)
```

## Steps

1. Store the values.
