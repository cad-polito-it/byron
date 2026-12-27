# _log_description

| 🖌️ |  |
| --- | --- |
| **Source** | [`__init__.py`](https://github.com/cad-polito-it/byron/blob/alpha/src/byron/__init__.py) |
| **Code time** | 27-Dec-2026 |
| **Commit** | *not committed yet* |
| **Doc time** | 27-Dec-2026 15:00:00 |

## Overview

One line on the logging for [`welcome`](welcome.md): the effective level of the logger `byron`; in parentheses, a warning if Byron's handler is not attached to it; and whether the progress bars are shown, with the reason if they are not ([`setup_logger`](../logging/setup_logger.md) records it). Above `INFO` the bars are hidden whatever the output, and no reason is given.

## Pseudocode

```text
level ← the effective level of 'byron'                                     # [1]
warning ← "(symbol not handled by Byron)" if Byron's handler is missing    # [2]
bars ← "showing progress bars", or "not showing ..." [(reason)]            # [3]
return "Log:  Level <level> <warning> · <bars>"                            # [4]
```

## Implementation

```python
def _log_description(symbol: str = '⚠️') -> str:
    # NOTE[GX]: new, for the welcome (27-dec-2026)
    from logging import getLevelName

    # [step 1]
    level = logging.logger.getEffectiveLevel()  # maybe set on the root logger
    # [step 2]
    handled = logging._handler in logging.logger.handlers
    warning = '' if handled else f' ({symbol} not handled by Byron)'
    # [step 3]
    bars = 'showing progress bars'
    if level > logging.INFO:
        bars = 'not ' + bars  # the level already says why
    elif logging._no_bars_reason:
        bars = f'not {bars} ({logging._no_bars_reason})'
    # [step 4]
    return f'Log:  Level {getLevelName(level)}{warning} · {bars}'
```
