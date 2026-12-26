# _counter

| 🖌️ |  |
| --- | --- |
| **Source** | [`grammar/parameter.py`](https://github.com/cad-polito-it/byron/blob/alpha/src/byron/grammar/parameter.py) |
| **Code time** | — |
| **Commit** | — *not committed (plus uncommitted changes)* |
| **Doc time** | 26-Dec-2026 |

## Overview

Builds the class of [`counter_parameter`](counter_parameter.md), cached so that there is only one class for each value of the option. The class counter (`COUNTER`) is shared by all the instances. A mutation increments it and takes the new value, whatever the strength; if the dump numbers the parameter, only when it has no value yet. Any value is correct. The class derives from [`ParameterABC`](../../classes/parameter/ParameterABC.md) directly, so `byron.operators.mutations` makes no mutation for it, and [`parameter_mutation_any`](../../operators/mutations/parameter_mutation_any.md) skips the counters numbered at dump.

## Pseudocode

```text
class T: COUNTER ← 0; NUMBERED_AT_DUMP ← numbered_at_dump       # [1]
mutate: if NUMBERED_AT_DUMP and value ≠ None: return            # [2]
        COUNTER += 1; value ← COUNTER                           # [3]
return T                                                        # [4]
```

## Implementation

```python
@cache
def _counter(numbered_at_dump: bool) -> type[ParameterABC]:

    class T(ParameterABC):
        __slots__ = []
        COUNTER = 0
        NUMBERED_AT_DUMP = numbered_at_dump

        def __init__(self) -> None:
            super().__init__()

        def is_correct(self, obj: Any) -> bool:
            return True

        def mutate(self, strength: float=1.0) -> None:
            if numbered_at_dump and self._value is not None:
                return
            T.COUNTER += 1
            self.value = T.COUNTER
    T._patch_info(name='Counter[]')
    return T
```
