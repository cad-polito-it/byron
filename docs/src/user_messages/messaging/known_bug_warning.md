# known_bug_warning

Function.

| | |
| --- | --- |
| Source | `user_messages/messaging.py` |
| Code last changed | `ff19574`, 2026-12-24, version 0.8a2.dev0 (style(src): annotate and document the code, and keep the earlier fixes) |
| Page written | 2026-12-24 |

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
