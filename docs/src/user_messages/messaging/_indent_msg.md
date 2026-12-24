# _indent_msg

| 🖌️ |  |
| --- | --- |
| **Source** | [`user_messages/messaging.py`](https://github.com/cad-polito-it/byron/blob/alpha/src/byron/user_messages/messaging.py) |
| **Code time** | 24-Dec-2026 12:56:41 |
| **Commit** | [`ff19574`](https://github.com/cad-polito-it/byron/commit/ff19574a683a44e6d08eaf9677da57b21986619f) *style(src): annotate and document the code, and keep the earlier fixes* |
| **Doc time** | 24-Dec-2026 13:35:13 |

## Overview

Starts a warning message on a new line and indents all its lines by two spaces, so that the text lines up under the warning header. Used by the functions of the module and by `profiles`.

## Implementation

```python
def _indent_msg(message: str) -> str:
    return "\n  " + message.replace("\n", "\n  ")
```
