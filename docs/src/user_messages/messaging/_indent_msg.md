# _indent_msg

Function.

| | |
| --- | --- |
| Source | `user_messages/messaging.py` |
| Code last changed | `ff19574`, 2026-12-24, version 0.8a2.dev0 (style(src): annotate and document the code, and keep the earlier fixes) |
| Page written | 2026-12-24 |

## Overview

Starts a warning message on a new line and indents all its lines by two spaces, so that the text lines up under the warning header. Used by the functions of the module and by `profiles`.

## Implementation

```python
def _indent_msg(message: str) -> str:
    return "\n  " + message.replace("\n", "\n  ")
```
