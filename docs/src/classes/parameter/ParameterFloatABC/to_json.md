# ParameterFloatABC.to_json

Method of `ParameterFloatABC`, defined in `src/byron/classes/parameter.py`.

## Overview

Returns the value of a float parameter as JSON-able data, together with its standard deviation (`_sigma`), so that the ES-like mutation continues from the same sigma after a checkpoint.

## Pseudocode

```text
return {value: self.value, sigma: self._sigma}      # (1)
```

## Steps

1. Return the value and the sigma. The value is not checked with `_is_json_value`.
