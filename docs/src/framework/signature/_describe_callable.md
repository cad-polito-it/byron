# _describe_callable

| 🖌️ |  |
| --- | --- |
| **Source** | [`framework/signature.py`](https://github.com/cad-polito-it/byron/blob/alpha/src/byron/framework/signature.py) |
| **Code time** | 13-Dec-2026 15:00:35 |
| **Commit** | [`e44a049`](https://github.com/cad-polito-it/byron/commit/e44a049fd900e1d86d6cdfc0b12b34b3797fcbe2) *feat(checkpoint)!: save every run as resumable JSON checkpoints* |
| **Doc time** | 24-Dec-2026 10:08:27 |

## Overview

Describes a function by its module and qualified name, and a `functools.partial` by the description of its function and its keyword arguments. Used by [`_describe`](_describe.md) (for the node checks) and [`_jsonable`](_jsonable.md).

## Implementation

```python
def _describe_callable(function) -> Any:
    if isinstance(function, partial):
        return {'function': _describe_callable(function.func), 'keywords': _jsonable(function.keywords)}
    return f'{getattr(function, "__module__", "?")}.{getattr(function, "__qualname__", type(function).__qualname__)}'
```
