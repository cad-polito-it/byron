# _resolve

| 🖌️ |  |
| --- | --- |
| **Source** | [`framework/signature.py`](https://github.com/cad-polito-it/byron/blob/alpha/src/byron/framework/signature.py) |
| **Code time** | 13-Dec-2026 15:00:35 |
| **Commit** | [`e44a049`](https://github.com/cad-polito-it/byron/commit/e44a049fd900e1d86d6cdfc0b12b34b3797fcbe2) *feat(checkpoint)!: save every run as resumable JSON checkpoints* |
| **Doc time** | 24-Dec-2026 10:08:27 |

## Overview

Turns the name of an element into its class, looking it up in `SE_DIRECTORY` (a class equals its name); anything else, or a name that is not defined, is returned as it is.

## Implementation

```python
def _resolve(element: Any) -> Any:
    if isinstance(element, str):
        return next((e for e in SE_DIRECTORY if e == element), element)
    return element
```
