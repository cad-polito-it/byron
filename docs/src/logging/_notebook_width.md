# _notebook_width

| 🖌️ |  |
| --- | --- |
| **Source** | [`logging.py`](https://github.com/cad-polito-it/byron/blob/alpha/src/byron/logging.py) |
| **Code time** | 19-Dec-2026 13:55:10 |
| **Commit** | [`9eeb930`](https://github.com/cad-polito-it/byron/commit/9eeb930437dd8fd236118c9178e47e8313e7c965) *feat(profiles): add profiles for notebook, debug and production* |
| **Doc time** | 24-Dec-2026 10:08:27 |

## Overview

Returns the width of the console in a notebook, read at every output: the environment variable `JUPYTER_COLUMNS`, else `COLUMNS`, else the default set by [`set_notebook_width`](set_notebook_width.md) (115, as in the notebook output of Rich). Used by [`_NotebookConsole`](_NotebookConsole.md).

## Implementation

```python
def _notebook_width() -> int:
    # NOTE[CC]: the fallback is set by set_notebook_width, e.g., by the profile
    # 'notebook', instead of a fixed 115 (19-dec-2026)
    return int(os.environ.get('JUPYTER_COLUMNS') or os.environ.get('COLUMNS') or _notebook_default_width)
```
