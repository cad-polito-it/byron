# ParameterFloatABC.from_json

Method of `ParameterFloatABC`, defined in `src/byron/classes/parameter.py`.

## Overview

Restores a float parameter from the data written by `to_json`: its value, through the `value` setter, and its standard deviation; data without a sigma, written before 22-Dec-2026, gets the initial one of the class (`SIGMA`).

## Pseudocode

```text
try:
    self.value ← data.value                                     # (1)
    self._sigma ← float(data.sigma if present else SIGMA)       # (2)
on KeyError, AssertionError, TypeError or ValueError p: raise SerializationError(p)  # (3)
```

## Steps

1. Assign the value through the setter, which checks it in paranoia mode.
2. Restore the sigma as a float, or use the initial one of the class.
3. Turn a missing value, an invalid value or a sigma that is not a number into `SerializationError`. The sigma is not checked to be positive here; `run_paranoia_checks` does it.
