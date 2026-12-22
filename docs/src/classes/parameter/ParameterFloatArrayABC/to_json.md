# ParameterFloatArrayABC.to_json

Method of `ParameterFloatArrayABC`, defined in `src/byron/classes/parameter.py`.

## Overview

Returns the value of a float array parameter as JSON-able data, together with its list of floats (`_raw_value`), from which mutations move the elements, and their standard deviation (`_sigma`).

## Pseudocode

```text
raw ← list(self._raw_value) if self._raw_value is not None else None  # (1)
return {value: self.value, raw: raw, sigma: self._sigma}              # (2)
```

## Steps

1. Copy the floats into a list, or use `None` if there are none.
2. Return the value, the floats and the sigma.
