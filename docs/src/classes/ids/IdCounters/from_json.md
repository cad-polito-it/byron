# IdCounters.from_json

Method of `IdCounters`, defined in `src/byron/classes/ids.py`.

## Overview

Moves each persistent counter past the value saved by `to_json`; a counter never moves back, and unknown or missing keys are ignored.

## Pseudocode

```text
for key in PERSISTENT:                                        # (1)
    if key ∈ data: advance(key, data[key])                    # (1)
on TypeError or ValueError: raise SerializationError          # (2)
```

## Steps

1. Advance each persistent counter to the saved value, if there is one.
2. A value that is not an integer raises `SerializationError`.
