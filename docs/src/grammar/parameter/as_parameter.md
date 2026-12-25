# as_parameter

| 🖌️ |  |
| --- | --- |
| **Source** | [`grammar/parameter.py`](https://github.com/cad-polito-it/byron/blob/alpha/src/byron/grammar/parameter.py) |
| **Code time** | — |
| **Commit** | — *not committed (plus uncommitted changes)* |
| **Doc time** | 25-Dec-2026 14:28:41 |

## Overview

Casts a string to a fixed parameter, a [`choice_parameter`](choice_parameter.md) with that string as its only alternative, and returns a parameter class as it is; anything else fails a paranoia check. Equal strings give the same class, as `choice_parameter` is cached. It is the twin of [`as_macro`](../macro/as_macro.md) for the parameters, public as `byron.g.as_parameter`. Used by [`macro`](../macro/macro.md) and [`alternative`](../frame/alternative.md).

## Implementation

```python
def as_parameter(element: type[ParameterABC] | str) -> type[ParameterABC]:
    if isinstance(element, str):
        return choice_parameter([element])
    assert check_valid_type(element, ParameterABC, subclass=True)
    return element
```
