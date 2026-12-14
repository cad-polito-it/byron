# ParameterArrayABC.to_json

Method of `ParameterArrayABC`, defined in `/src/byron/classes/parameter.py`.

## Overview

Returns the value of an array parameter as JSON-able data, together with its list of symbols (`_raw_value`), from which partial mutations rebuild the value.

## Pseudocode

```text
raw ← list(self._raw_value) if self._raw_value is not None else None  # (1)
return {value: self.value, raw: raw}                                  # (2)
```

## Steps

1. Copy the symbols into a list, or use `None` if there are none.
2. Return the value and the symbols. The value is not checked with `_is_json_value`.
