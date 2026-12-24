# _describe_callable

Function.

| | |
| --- | --- |
| Source | `framework/signature.py` |
| Code last changed | `e44a049`, 2026-12-13, version 0.8a1.dev67 (feat(checkpoint)!: save every run as resumable JSON checkpoints) |
| Page written | 2026-12-24 |


## Overview

Describes a function by its module and qualified name, and a `functools.partial` by the description of its function and its keyword arguments. Used by [`_describe`](_describe.md) (for the node checks) and [`_jsonable`](_jsonable.md).

## Implementation

```python
def _describe_callable(function) -> Any:
    if isinstance(function, partial):
        return {'function': _describe_callable(function.func), 'keywords': _jsonable(function.keywords)}
    return f'{getattr(function, "__module__", "?")}.{getattr(function, "__qualname__", type(function).__qualname__)}'
```
