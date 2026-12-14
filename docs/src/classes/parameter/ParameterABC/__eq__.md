# ParameterABC.__eq__

Method of `ParameterABC`, defined in `/src/byron/classes/parameter.py`.

## Overview

Two parameters are equal if they have exactly the same class, the same key and the same value. Keys are unique, so in practice a parameter is equal only to itself or to a deep copy of it.

## Pseudocode

```text
if type(self) ≠ type(other): return False                  # (1)
return self.key = other.key and self.value = other.value   # (2)
```

## Steps

1. Parameters of different classes are different.
2. Otherwise compare keys and values.
