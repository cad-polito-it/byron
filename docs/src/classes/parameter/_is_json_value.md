# _is_json_value

Function.

| | |
| --- | --- |
| Source | `classes/parameter.py` |
| Code last changed | `e44a049`, 2026-12-13, version 0.8a1.dev67 (feat(checkpoint)!: save every run as resumable JSON checkpoints) |
| Page written | 2026-12-24 |


## Overview

Tells whether a value survives a JSON round trip unchanged: `None`, a `bool`, `int`, `float` or `str`, or a list of such values. Tuples are not JSON values (they come back as lists). Used by [`ParameterABC.to_json`](ParameterABC.md).

## Implementation

```python
def _is_json_value(value: Any) -> bool:
    if value is None or isinstance(value, (bool, int, float, str)):
        return True
    return isinstance(value, list) and all(_is_json_value(v) for v in value)
```
