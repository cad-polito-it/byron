# FitnessLog.clear

Method of `FitnessLog`, defined in `/src/byron/fitness_log.py`.

## Overview

Removes all the entries from the log.

## Pseudocode

```text
self._log.clear()  # (1)
```

## Steps

1. Empty the deque; the size limit is kept.
