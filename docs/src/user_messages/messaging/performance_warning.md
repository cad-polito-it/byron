# performance_warning

Function.

| | |
| --- | --- |
| Source | `user_messages/messaging.py` |
| Code last changed | `cba49b4`, 2026-12-20, version 0.8a2.dev0 (feat(framework)!: cast strings to Auto# macros, default first_macro by target) |
| Page written | 2026-12-24 |

## Overview

Issues a [`ByronPerformanceWarning`](ByronPerformanceWarning.md) with the message, indented by [`_indent_msg`](_indent_msg.md), and returns `True`, so that it can be called inside an `assert` and disappears with `-O`. The stack level is `BASE_STACKLEVEL` (3) plus `stacklevel_offset`, so that the warning points at the caller of the function that called this one; a function that wraps it adds 1 to the offset.

## Implementation

```python
def performance_warning(message: str, stacklevel_offset: int = 0) -> bool:
    warnings.warn(f"{_indent_msg(message)}", ByronPerformanceWarning, stacklevel=BASE_STACKLEVEL + stacklevel_offset)
    return True
```
