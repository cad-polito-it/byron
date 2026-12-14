# View.__getitem__

Method of `View`, defined in `/src/byron/sys.py`.

## Overview

Returns the value of a key, raising `KeyError` if it is missing.

## Pseudocode

```text
if item ∉ self._data: raise KeyError(item)  # (1)
return self._data[item]                     # (2)
```

## Steps

1. Raise `KeyError` for a missing key.
2. Return the value.
