# counter_parameter

Function.

| | |
| --- | --- |
| Source | `framework/parameter.py` |
| Code last changed | `f2809cb`, 2026-12-19, version 0.8a1.dev68 (style: annotate src and examples with types) |
| Page written | 2026-12-24 |


## Overview

Class factory: a simple counter, cached so that there is only one class. The class counter (`COUNTER`) is shared by all the instances; a mutation increments it and takes the new value, so every mutation gives a different value, whatever the strength. Any value is correct. Unlike the other parameters it does not derive from one of the ABCs of `src/byron/classes/parameter.py` other than [`ParameterABC`](../../classes/parameter/ParameterABC.md), so `byron.operators.mutations` makes no mutation for it.

## Implementation

```python
@cache
def counter_parameter() -> type[ParameterABC]:
    class T(ParameterABC):
        __slots__ = []  # Preventing the automatic creation of __dict__
        COUNTER = 0

        def __init__(self) -> None:
            super().__init__()

        def is_correct(self, obj: Any) -> bool:
            return True

        def mutate(self, strength: float = 1.0) -> None:
            T.COUNTER += 1
            self.value = T.COUNTER

    T._patch_info(name='Counter[]')
    return T
```
