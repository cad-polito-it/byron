# _ieee_to_ordinal

| 🖌️ |  |
| --- | --- |
| **Source** | [`grammar/parameter.py`](https://github.com/cad-polito-it/byron/blob/alpha/src/byron/grammar/parameter.py) |
| **Code time** | — |
| **Commit** | — *not committed (plus uncommitted changes)* |
| **Doc time** | 26-Dec-2026 |

## Overview

Position of a value among those of its format: consecutive values have consecutive positions, 0.0 is at 0 and -0.0 at -1. The inverse of [`_ieee_from_ordinal`](_ieee_from_ordinal.md).

## Pseudocode

```text
raw ← bit pattern of value                                                      # [1]
return raw, or -(raw without the sign) - 1 if the sign bit is set               # [2]
```

## Implementation

```python
def _ieee_to_ordinal(value: float, bits: int) -> int:
    # [step 1]
    code, raw_code, _ = _IEEE_FORMATS[bits]
    raw = struct.unpack('<' + raw_code, struct.pack('<' + code, value))[0]
    # [step 2]
    sign = 1 << (bits - 1)
    return sign - raw - 1 if raw & sign else raw
```
