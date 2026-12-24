# set_notebook_width

Function.

| | |
| --- | --- |
| Source | `logging.py` |
| Code last changed | `9eeb930`, 2026-12-19, version 0.8a1.dev68 (feat(profiles): add profiles for notebook, debug and production) |
| Page written | 2026-12-24 |

## Overview

Sets the width of the output in a notebook when none is given: the variables `JUPYTER_COLUMNS` and `COLUMNS`, if set, still win. The width takes effect at the next output and has no effect in a terminal. In paranoia mode, it asserts that `columns` is at least 1. Called by the `notebook` profile.

## Implementation

```python
def set_notebook_width(columns: int) -> None:
    global _notebook_default_width
    assert columns >= 1, f"{PARANOIA_VALUE_ERROR}: invalid width {columns}: expected at least 1 column"
    _notebook_default_width = columns
```
