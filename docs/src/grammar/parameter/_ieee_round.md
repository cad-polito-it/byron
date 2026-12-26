# _ieee_round

| 🖌️ |  |
| --- | --- |
| **Source** | [`grammar/parameter.py`](https://github.com/cad-polito-it/byron/blob/alpha/src/byron/grammar/parameter.py) |
| **Code time** | — |
| **Commit** | — *not committed (plus uncommitted changes)* |
| **Doc time** | 26-Dec-2026 |

## Overview

Rounds a value to the nearest one of the IEEE 754 format of `bits` bits, by packing and unpacking it with `struct`.

## Pseudocode

```text
return unpack(pack(value))                                                      # [1]
```

## Implementation

```python
def _ieee_round(value: float, bits: int) -> float:
    # [step 1]
    code = '<' + _IEEE_FORMATS[bits][0]
    return struct.unpack(code, struct.pack(code, value))[0]
```
