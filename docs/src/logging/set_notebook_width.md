# set_notebook_width

| 🖌️ |  |
| --- | --- |
| **Source** | [`logging.py`](https://github.com/cad-polito-it/byron/blob/alpha/src/byron/logging.py) |
| **Code time** | 19-Dec-2026 13:55:10 |
| **Commit** | [`9eeb930`](https://github.com/cad-polito-it/byron/commit/9eeb930437dd8fd236118c9178e47e8313e7c965) *feat(profiles): add profiles for notebook, debug and production* |
| **Doc time** | 24-Dec-2026 10:08:27 |

## Overview

Sets the width of the output in a notebook when none is given: the variables `JUPYTER_COLUMNS` and `COLUMNS`, if set, still win. The width takes effect at the next output and has no effect in a terminal. In paranoia mode, it asserts that `columns` is at least 1. Called by the `notebook` profile.

## Implementation

```python
def set_notebook_width(columns: int) -> None:
    global _notebook_default_width
    assert columns >= 1, f"{PARANOIA_VALUE_ERROR}: invalid width {columns}: expected at least 1 column"
    _notebook_default_width = columns
```
