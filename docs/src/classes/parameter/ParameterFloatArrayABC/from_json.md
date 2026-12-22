# ParameterFloatArrayABC.from_json

Method of `ParameterFloatArrayABC`, defined in `src/byron/classes/parameter.py`.

## Overview

Restores a float array parameter from the data written by `to_json`: first its list of floats, then its value through the `value` setter, then its standard deviation; data without a sigma gets the initial one of the class (`SIGMA`).

## Pseudocode

```text
try:
    self._raw_value ← None if data.raw is None else [float(e) for e in data.raw]  # (1)
    self.value ← data.value                                                     # (2)
    self._sigma ← float(data.sigma if present else SIGMA)                       # (3)
on KeyError, AssertionError, TypeError or ValueError p: raise SerializationError(p)  # (4)
```

## Steps

1. Restore the floats as a list, or `None`.
2. Assign the value through the setter, which checks it in paranoia mode.
3. Restore the sigma as a float, or use the initial one of the class.
4. Turn a missing key, an invalid value, or an element or a sigma that is not a number into `SerializationError`. The floats are not checked against the value.
