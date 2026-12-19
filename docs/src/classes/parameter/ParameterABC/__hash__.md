# ParameterABC.__hash__

Method of `ParameterABC`, defined in `src/byron/classes/parameter.py`.

## Overview

Hashes a parameter by its class, key and value, consistently with `__eq__`. The hash changes when the value changes, so a parameter must not be mutated while it is in a set or used as a key. Shared parameters have a key too, since 17-Dec-2026 (known bug H3).

## Pseudocode

```text
return hash((class(self), self.key, self.value))  # (1)
```

## Steps

1. Return the hash of the triple; an unhashable value (e.g., a list) raises `TypeError`.
