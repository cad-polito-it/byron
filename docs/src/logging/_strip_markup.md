# _strip_markup

| 🖌️ |  |
| --- | --- |
| **Source** | [`logging.py`](https://github.com/cad-polito-it/byron/blob/alpha/src/byron/logging.py) |
| **Code time** | 27-Dec-2026 |
| **Commit** | *not committed yet* |
| **Doc time** | 27-Dec-2026 12:40:00 |

## Overview

A filter of the logger `byron`: removes the markup of Rich, such as `[b]…[/b]`, from every message, unless Byron's handler was set up to render it ([`setup_logger`](setup_logger.md) sets the flag `_rich_is_active`). The handlers of the application thus get plain text. A message logged with `extra={'markup': False}`, or that is not valid markup, is left as it is. No message is dropped.

## Pseudocode

```text
if ¬rich_is_active ∧ the record does not refuse markup:                    # [1]
    message ← the formatted message, without markup; unchanged if invalid  # [2]
return True
```

## Implementation

```python
def _strip_markup(record: logging.LogRecord) -> bool:
    # [step 1]
    # NOTE[GX]: the handlers of an application showed the markup as text
    # (27-dec-2026)
    if not _rich_is_active and getattr(record, 'markup', True):
        # [step 2]
        # an exception in a filter would reach the code that logs the message
        try:
            record.msg = Text.from_markup(record.getMessage()).plain
            record.args = None  # already in the message
        except MarkupError:
            pass
    return True
```
