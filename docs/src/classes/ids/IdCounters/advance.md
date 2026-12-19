# IdCounters.advance

Method of `IdCounters`, defined in `src/byron/classes/ids.py`.

## Overview

Moves the counter of a key to at least a value, never back: the next id is then above it. Used after loading a checkpoint, so that new ids never collide with the loaded ones.

## Pseudocode

```text
with the lock: counters[key] ← max(counters[key], int(value))  # (1)
```

## Steps

1. Under the lock, keep the larger of the current counter and the value.
