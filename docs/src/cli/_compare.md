# _compare

| 🖌️ |  |
| --- | --- |
| **Source** | [`cli.py`](https://github.com/cad-polito-it/byron/blob/alpha/src/byron/cli.py) |
| **Code time** | 27-Dec-2026 16:03:12 |
| **Commit** | [`7494224`](https://github.com/cad-polito-it/byron/commit/7494224b9b71c142c5263060da970ba593dcb94b) *feat(python): make Byron compatible with Python 3.13* (plus uncommitted changes) |
| **Doc time** | 27-Dec-2026 16:03:12 |

## Overview

Compares two fitness values for sorting, best first, `None` and NaN last: returns -1 if the first is fitter, 1 if the second is, 0 if neither. Used by [`_records`](_records.md) with `cmp_to_key`.

## Implementation

```python
def _compare(a: FitnessABC | None, b: FitnessABC | None) -> int:
    # NOTE[GX]: NaN last, as it can not be compared (27-dec-2026)
    is_missing, is_other_missing = (f is None or _has_nan(f) for f in (a, b))
    if is_missing or is_other_missing:
        return is_missing - is_other_missing
    assert a is not None and b is not None
    return -1 if a > b else 1 if b > a else 0
```
