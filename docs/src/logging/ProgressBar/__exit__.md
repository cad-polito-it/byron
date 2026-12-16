# ProgressBar.__exit__

Method of `ProgressBar`, defined in `src/byron/logging.py`.

## Overview

Stops the bar when the `with` block ends, normally or with an exception, together with the bars nested in it that are still running.

## Pseudocode

```text
stop_progress(self)  # (1)
```

## Steps

1. Stop the bar and the bars nested in it; the exception, if any, propagates.
