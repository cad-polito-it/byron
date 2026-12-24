# check_value_range

| 🖌️ |  |
| --- | --- |
| **Source** | [`user_messages/checks.py`](https://github.com/cad-polito-it/byron/blob/alpha/src/byron/user_messages/checks.py) |
| **Code time** | 16-Dec-2026 19:20:37 |
| **Commit** | [`a20d522`](https://github.com/cad-polito-it/byron/commit/a20d522a6ba9ff1dae1489b240f292731f18878f) *feat!: rewrite logging on Rich, merge the EAs into simple_ea, add $stripped* |
| **Doc time** | 24-Dec-2026 10:08:27 |

## Overview

A paranoia check, meant for `assert`s: tells whether `val` is in the half-open range [`min_`, `max_`); either limit may be `None`. It raises [`ByronError`](../exception/ByronError.md) (`PARANOIA_VALUE_ERROR`) after logging the problem if it is not, so it never returns `False`.

## Implementation

```python
def check_value_range(val: Number, min_: Number | None = None, max_: Number | None = None) -> bool:
    if min_ is not None and val < min_:
        byron_logging.error("ValueError: %s < %s (min)", repr(val), repr(min_))
        raise ByronError(PARANOIA_VALUE_ERROR)
    if max_ is not None and val >= max_:
        byron_logging.error("ValueError: %s >= %s (max)", repr(val), repr(max_))
        raise ByronError(PARANOIA_VALUE_ERROR)
    return True
```
