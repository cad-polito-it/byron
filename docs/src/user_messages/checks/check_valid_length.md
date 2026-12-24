# check_valid_length

| 🖌️ |  |
| --- | --- |
| **Source** | [`user_messages/checks.py`](https://github.com/cad-polito-it/byron/blob/alpha/src/byron/user_messages/checks.py) |
| **Code time** | 16-Dec-2026 19:20:37 |
| **Commit** | [`a20d522`](https://github.com/cad-polito-it/byron/commit/a20d522a6ba9ff1dae1489b240f292731f18878f) *feat!: rewrite logging on Rich, merge the EAs into simple_ea, add $stripped* |
| **Doc time** | 24-Dec-2026 10:08:27 |

## Overview

A paranoia check, meant for `assert`s: tells whether `len(obj)` is in the half-open range [`min_length`, `max_length`); either limit may be `None`. It raises [`ByronError`](../exception/ByronError.md) (`PARANOIA_VALUE_ERROR`) after logging the problem if it is not. The `return False` after each `raise` is unreachable.

## Known bugs

- **L29** (Low): the `return False` after each `raise` is unreachable.

## Implementation

```python
def check_valid_length(obj: Collection, min_length: int | None = None, max_length: int | None = None) -> bool:
    if min_length is not None and len(obj) < min_length:
        byron_logging.error("ValueError: incorrect length: len(%s) < %s", repr(obj), repr(min_length))
        raise ByronError(PARANOIA_VALUE_ERROR)
        return False
    if max_length is not None and len(obj) >= max_length:
        byron_logging.error("ValueError: incorrect length: len(%s) >= %s", repr(obj), repr(max_length))
        raise ByronError(PARANOIA_VALUE_ERROR)
        return False
    return True
```
