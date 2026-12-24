# check_value_range

Function.

| | |
| --- | --- |
| Source | `user_messages/checks.py` |
| Code last changed | `a20d522`, 2026-12-16, version 0.8a1.dev68 (feat!: rewrite logging on Rich, merge the EAs into simple_ea, add $stripped) |
| Page written | 2026-12-24 |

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
