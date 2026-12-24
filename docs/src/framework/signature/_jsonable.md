# _jsonable

Function.

| | |
| --- | --- |
| Source | `framework/signature.py` |
| Code last changed | `e44a049`, 2026-12-13, version 0.8a1.dev67 (feat(checkpoint)!: save every run as resumable JSON checkpoints) |
| Page written | 2026-12-24 |


## Overview

Converts a value into an equivalent and deterministic JSON-able value: scalars as they are, lists and tuples as lists, dictionaries with string keys, sets sorted by their JSON text, a callable by its description in angle brackets, and any other object by its type name (never its `repr`, which may contain a memory address). Used by [`signature`](signature.md) and [`_describe`](_describe.md).

## Implementation

```python
def _jsonable(value: Any) -> Any:
    if value is None or isinstance(value, (bool, int, float, str)):
        return value
    if isinstance(value, (list, tuple)):
        return [_jsonable(v) for v in value]
    if isinstance(value, dict):
        return {str(k): _jsonable(v) for k, v in value.items()}
    if isinstance(value, (set, frozenset)):
        return sorted((_jsonable(v) for v in value), key=lambda v: json.dumps(v, sort_keys=True))
    if callable(value):
        return f'<{_describe_callable(value)}>'
    # no repr(): it may contain the memory address of the object
    return f'<{type(value).__qualname__}>'
```
