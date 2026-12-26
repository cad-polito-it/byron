# _check_initial_value

| 🖌️ |  |
| --- | --- |
| **Source** | [`grammar/parameter.py`](https://github.com/cad-polito-it/byron/blob/alpha/src/byron/grammar/parameter.py) |
| **Code time** | — |
| **Commit** | — *not committed (plus uncommitted changes)* |
| **Doc time** | 26-Dec-2026 |

## Overview

Paranoia check of an `initial_value` against the range of a float: a finite number in `[min_, max_)`, or `[min_, max_]` if `closed`, or a tuple `(min, max)` with `min < max` within the range.

## Pseudocode

```text
if a number: assert finite and in the range                                     # [1]
else: assert a tuple of two numbers                                             # [2]
      assert min_ ≤ low < high ≤ max_                                           # [3]
```

## Implementation

```python
def _check_initial_value(initial_value: Any, min_: float, max_: float, *, closed: bool) -> bool:
    # [step 1]
    if isinstance(initial_value, Number):
        assert math.isfinite(initial_value) and (min_ <= initial_value < max_ or (closed and initial_value == max_)), (
            f"{PARANOIA_VALUE_ERROR}: invalid initial value {initial_value}: expected a value in {min_}–{max_}"
        )
        return True
    # [step 2]
    assert check_valid_type(initial_value, tuple)
    assert check_valid_length(initial_value, 2, 3)
    low, high = initial_value
    assert check_valid_type(low, Number)
    assert check_valid_type(high, Number)
    # [step 3]
    assert math.isfinite(low) and math.isfinite(high) and min_ <= low < high <= max_, (
        f"{PARANOIA_VALUE_ERROR}: invalid initial range {initial_value}: expected min < max within {min_}–{max_}"
    )
    return True
```
