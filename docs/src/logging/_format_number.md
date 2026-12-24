# _format_number

Function.

| | |
| --- | --- |
| Source | `logging.py` |
| Code last changed | `a20d522`, 2026-12-16, version 0.8a1.dev68 (feat!: rewrite logging on Rich, merge the EAs into simple_ea, add $stripped) |
| Page written | 2026-12-24 |

## Overview

Formats an amount, without decimals when it is an integer and with two otherwise. Used by [`_CountColumn`](_CountColumn.md) and [`_log_progress`](_log_progress.md).

## Implementation

```python
def _format_number(number: float) -> str:
    return f"{number:.0f}" if float(number).is_integer() else f"{number:.2f}"
```
