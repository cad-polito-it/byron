# _notebook_width

Function.

| | |
| --- | --- |
| Source | `logging.py` |
| Code last changed | `9eeb930`, 2026-12-19, version 0.8a1.dev68 (feat(profiles): add profiles for notebook, debug and production) |
| Page written | 2026-12-24 |

## Overview

Returns the width of the console in a notebook, read at every output: the environment variable `JUPYTER_COLUMNS`, else `COLUMNS`, else the default set by [`set_notebook_width`](set_notebook_width.md) (115, as in the notebook output of Rich). Used by [`_NotebookConsole`](_NotebookConsole.md).

## Implementation

```python
def _notebook_width() -> int:
    # NOTE[CC]: the fallback is set by set_notebook_width, e.g., by the profile
    # 'notebook', instead of a fixed 115 (19-dec-2026)
    return int(os.environ.get('JUPYTER_COLUMNS') or os.environ.get('COLUMNS') or _notebook_default_width)
```
