# FitnessLog.__len__

Method of `FitnessLog`, defined in `/src/byron/fitness_log.py`.

## Overview

The number of entries currently in the log, at most `max_size`.

## Pseudocode

```text
return len(self._log)  # (1)
```

## Steps

1. Return the length of the deque.
