# _is_json_scalar

Function.

| | |
| --- | --- |
| Source | `classes/population.py` |
| Code last changed | `94158eb`, 2026-12-18, version 0.8a1.dev68 (fix: keep packed trees in crossovers, and fix M23, L7, L9, L18, L32-L34) |
| Page written | 2026-12-24 |


## Overview

Tells whether an extra parameter can be saved in a checkpoint: `None`, a `bool`, an `int`, a `float` or a `str`. Used by [`Population.to_json`](Population.md).

## Implementation

```python
def _is_json_scalar(value: Any) -> bool:
    return value is None or isinstance(value, (bool, int, float, str))
```
