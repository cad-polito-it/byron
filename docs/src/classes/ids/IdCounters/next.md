# IdCounters.next

Method of `IdCounters`, defined in `src/byron/classes/ids.py`.

## Overview

Returns a new id for a key: the last one given, plus one. Each key counts on its own, so the ids of a kind are unique within the process and grow in order of creation.

## Pseudocode

```text
with the lock:                                                # (1)
    counters[key] ← counters[key] + 1                         # (1)
    return counters[key]                                      # (1)
```

## Steps

1. Under the lock, increment the counter of the key and return its new value.
