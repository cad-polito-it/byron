# check_valid_length

Function.

| | |
| --- | --- |
| Source | `user_messages/checks.py` |
| Code last changed | `a20d522`, 2026-12-16, version 0.8a1.dev68 (feat!: rewrite logging on Rich, merge the EAs into simple_ea, add $stripped) |
| Page written | 2026-12-24 |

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
