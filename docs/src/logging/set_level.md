# set_level

Function.

| | |
| --- | --- |
| Source | `logging.py` |
| Code last changed | `a20d522`, 2026-12-16, version 0.8a1.dev68 (feat!: rewrite logging on Rich, merge the EAs into simple_ea, add $stripped) |
| Page written | 2026-12-24 |

## Overview

Sets the threshold of the logger `byron`: messages below `level` are dropped. The level is a number, such as `byron.logging.INFO`, or its name in any case. It is what `byron.logger.setLevel` used to be: that method is deprecated, see [`_deprecated_set_level`](_deprecated_set_level.md).

## Implementation

```python
def set_level(level: int | str) -> None:
    _set_threshold(logger, level.upper() if isinstance(level, str) else level)
```
