# ParameterABC.generate_new_key

Static method of `ParameterABC`, defined in `/src/byron/classes/parameter.py`.

## Overview

Returns a new parameter key from a process-wide counter. Keys identify parameters and, for structural parameters, the key of their `LINK` edge in the genome multigraph. The counter is not saved in checkpoints (known bug L6).

## Pseudocode

```text
_LAST_BYRON_PARAMETER += 1        # (1)
return _LAST_BYRON_PARAMETER      # (1)
```

## Steps

1. Increment the class-wide counter and return its new value; the first key is 1.
