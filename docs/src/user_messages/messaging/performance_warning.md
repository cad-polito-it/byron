# performance_warning

| 🖌️ |  |
| --- | --- |
| **Source** | [`user_messages/messaging.py`](https://github.com/cad-polito-it/byron/blob/alpha/src/byron/user_messages/messaging.py) |
| **Code time** | 24-Dec-2026 12:56:41 |
| **Commit** | [`ff19574`](https://github.com/cad-polito-it/byron/commit/ff19574a683a44e6d08eaf9677da57b21986619f) *style(src): annotate and document the code, and keep the earlier fixes* |
| **Doc time** | 24-Dec-2026 13:35:13 |

## Overview

Issues a [`ByronPerformanceWarning`](ByronPerformanceWarning.md) with the message, indented by [`_indent_msg`](_indent_msg.md), and returns `True`, so that it can be called inside an `assert` and disappears with `-O`. The stack level is `BASE_STACKLEVEL` (3) plus `stacklevel_offset`, so that the warning points at the caller of the function that called this one; a function that wraps it adds 1 to the offset.

## Implementation

```python
def performance_warning(message: str, stacklevel_offset: int = 0) -> bool:
    warnings.warn(
        f"{_indent_msg(message)}",
        ByronPerformanceWarning,
        stacklevel=BASE_STACKLEVEL + stacklevel_offset,
    )
    return True
```
