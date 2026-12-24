# counter_parameter

| 🖌️ |  |
| --- | --- |
| **Source** | [`framework/parameter.py`](https://github.com/cad-polito-it/byron/blob/alpha/src/byron/framework/parameter.py) |
| **Code time** | 24-Dec-2026 12:56:41 |
| **Commit** | [`ff19574`](https://github.com/cad-polito-it/byron/commit/ff19574a683a44e6d08eaf9677da57b21986619f) *style(src): annotate and document the code, and keep the earlier fixes* |
| **Doc time** | 24-Dec-2026 13:35:13 |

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
