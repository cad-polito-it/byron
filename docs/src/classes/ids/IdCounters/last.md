# IdCounters.last

Method of `IdCounters`, defined in `src/byron/classes/ids.py`.

## Overview

Returns the last id given for a key, or 0 if none was given; it does not change the counter.

## Pseudocode

```text
return counters.get(key, 0)                                   # (1)
```

## Steps

1. Read the counter without creating the key.
