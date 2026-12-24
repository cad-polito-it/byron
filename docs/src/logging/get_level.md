# get_level

Function.

| | |
| --- | --- |
| Source | `logging.py` |
| Code last changed | `a20d522`, 2026-12-16, version 0.8a1.dev68 (feat!: rewrite logging on Rich, merge the EAs into simple_ea, add $stripped) |
| Page written | 2026-12-24 |

## Overview

Returns the threshold of the logger `byron`.

## Implementation

```python
def get_level() -> int:
    return logger.level
```
