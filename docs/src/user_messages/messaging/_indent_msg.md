# _indent_msg

Function.

| | |
| --- | --- |
| Source | `user_messages/messaging.py` |
| Code last changed | `f2809cb`, 2026-12-19, version 0.8a1.dev68 (style: annotate src and examples with types) |
| Page written | 2026-12-24 |

## Overview

Starts a warning message on a new line and indents all its lines by two spaces, so that the text lines up under the warning header. Used by the functions of the module and by `profiles`.

## Implementation

```python
def _indent_msg(message: str) -> str:
    return "\n  " + message.replace("\n", "\n  ")
```
