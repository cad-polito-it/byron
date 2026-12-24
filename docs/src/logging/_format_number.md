# _format_number

| 🖌️ |  |
| --- | --- |
| **Source** | [`logging.py`](https://github.com/cad-polito-it/byron/blob/alpha/src/byron/logging.py) |
| **Code time** | 16-Dec-2026 19:20:37 |
| **Commit** | [`a20d522`](https://github.com/cad-polito-it/byron/commit/a20d522a6ba9ff1dae1489b240f292731f18878f) *feat!: rewrite logging on Rich, merge the EAs into simple_ea, add $stripped* |
| **Doc time** | 24-Dec-2026 10:08:27 |

## Overview

Formats an amount, without decimals when it is an integer and with two otherwise. Used by [`_CountColumn`](_CountColumn.md) and [`_log_progress`](_log_progress.md).

## Implementation

```python
def _format_number(number: float) -> str:
    return f"{number:.0f}" if float(number).is_integer() else f"{number:.2f}"
```
