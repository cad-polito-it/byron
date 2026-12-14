# FitnessLog.__iadd__

Method of `FitnessLog`, defined in `/src/byron/fitness_log.py`.

## Overview

Appends a value to the log, with the current time: `log += fitness`. When the log is full, the oldest entry is dropped.

## Pseudocode

```text
append (now(), value) to self._log   # (1)
return self                          # (2)
```

## Steps

1. Append the pair of the current local time and the value.
2. Return the log, as in-place operators must.
