# _is_json_scalar

| 🖌️ |  |
| --- | --- |
| **Source** | [`classes/population.py`](https://github.com/cad-polito-it/byron/blob/alpha/src/byron/classes/population.py) |
| **Code time** | 18-Dec-2026 21:36:30 |
| **Commit** | [`94158eb`](https://github.com/cad-polito-it/byron/commit/94158ebba884031e02a6d0858ce4cb66f57bb170) *fix: keep packed trees in crossovers, and fix M23, L7, L9, L18, L32-L34* |
| **Doc time** | 24-Dec-2026 10:08:27 |

## Overview

Tells whether an extra parameter can be saved in a checkpoint: `None`, a `bool`, an `int`, a `float` or a `str`. Used by [`Population.to_json`](Population.md).

## Implementation

```python
def _is_json_scalar(value: Any) -> bool:
    return value is None or isinstance(value, (bool, int, float, str))
```
