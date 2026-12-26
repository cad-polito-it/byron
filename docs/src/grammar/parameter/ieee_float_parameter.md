# ieee_float_parameter

| 🖌️ |  |
| --- | --- |
| **Source** | [`grammar/parameter.py`](https://github.com/cad-polito-it/byron/blob/alpha/src/byron/grammar/parameter.py) |
| **Code time** | — |
| **Commit** | — *not committed (plus uncommitted changes)* |
| **Doc time** | 26-Dec-2026 |

## Overview

Class factory: a finite float of the IEEE 754 format of `bits` bits (16, 32 or 64; Python has no binary128), with no infinities and no `nan`. A value is drawn from `initial_value`, `(-1, 1)` by default, when it is new and at each mutation of strength 1; smaller mutations move over the whole format (see [`_ieee_float`](_ieee_float.md)).

## Pseudocode

```text
check bits and initial_value ([_check_initial_value])                          # [1]
initial ← initial_value as a tuple, or as a number rounded to the format        # [2]
return _ieee_float(bits, initial, repr(initial))                                # [3]
```

## Implementation

```python
def ieee_float_parameter(bits: int, *, initial_value: float | tuple[float, float] = (-1, 1)) -> type[ParameterABC]:
    # [step 1]
    assert check_valid_type(bits, int)
    assert bits in _IEEE_FORMATS, (
        f"{PARANOIA_VALUE_ERROR}: invalid number of bits {bits}: expected 16, 32 or 64 — Python has no binary128"
    )
    largest = {16: 65504.0, 32: float.fromhex('0x1.fffffep127'), 64: sys.float_info.max}[bits]
    assert _check_initial_value(initial_value, -largest, largest, closed=True)
    # [step 2]
    if isinstance(initial_value, tuple):
        initial = (float(initial_value[0]), float(initial_value[1]))
        assert _ieee_bounds(*initial, bits)[0] < initial[1], (
            f"{PARANOIA_VALUE_ERROR}: empty initial range {initial}: expected a value of {bits} bits in it"
        )
    else:
        initial = _ieee_round(initial_value, bits)
    # [step 3]
    return _ieee_float(bits, initial, repr(initial))
```
