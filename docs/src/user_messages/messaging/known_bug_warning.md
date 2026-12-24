# known_bug_warning

| 🖌️ |  |
| --- | --- |
| **Source** | [`user_messages/messaging.py`](https://github.com/cad-polito-it/byron/blob/alpha/src/byron/user_messages/messaging.py) |
| **Code time** | 24-Dec-2026 12:56:41 |
| **Commit** | [`ff19574`](https://github.com/cad-polito-it/byron/commit/ff19574a683a44e6d08eaf9677da57b21986619f) *style(src): annotate and document the code, and keep the earlier fixes* |
| **Doc time** | 24-Dec-2026 13:35:13 |

## Overview

Issues a [`ByronKnownBugWarning`](ByronKnownBugWarning.md) saying that a function has known bugs and should not be used, and returns `True`, so that it can be called inside an `assert`. `function` is the name of the function; the stack level follows the other warning functions.

## Implementation

```python
def known_bug_warning(function: str, stacklevel_offset: int = 0) -> bool:
    warnings.warn(
        f"{_indent_msg(function + ' has known bugs and should not be used')}",
        ByronKnownBugWarning,
        stacklevel=BASE_STACKLEVEL + stacklevel_offset,
    )
    return True
```
