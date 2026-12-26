# _ieee_from_ordinal

| 🖌️ |  |
| --- | --- |
| **Source** | [`grammar/parameter.py`](https://github.com/cad-polito-it/byron/blob/alpha/src/byron/grammar/parameter.py) |
| **Code time** | — |
| **Commit** | — *not committed (plus uncommitted changes)* |
| **Doc time** | 26-Dec-2026 |

## Overview

Value at a position, the inverse of [`_ieee_to_ordinal`](_ieee_to_ordinal.md).

## Pseudocode

```text
raw ← bit pattern at the position                                               # [1]
return the value of raw                                                         # [2]
```

## Implementation

```python
def _ieee_from_ordinal(ordinal: int, bits: int) -> float:
    # [step 1]
    code, raw_code, _ = _IEEE_FORMATS[bits]
    raw = ordinal if ordinal >= 0 else (1 << (bits - 1)) - ordinal - 1
    # [step 2]
    return struct.unpack('<' + code, struct.pack('<' + raw_code, raw))[0]
```
