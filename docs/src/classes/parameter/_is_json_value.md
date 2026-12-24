# _is_json_value

| 🖌️ |  |
| --- | --- |
| **Source** | [`classes/parameter.py`](https://github.com/cad-polito-it/byron/blob/alpha/src/byron/classes/parameter.py) |
| **Code time** | 13-Dec-2026 15:00:35 |
| **Commit** | [`e44a049`](https://github.com/cad-polito-it/byron/commit/e44a049fd900e1d86d6cdfc0b12b34b3797fcbe2) *feat(checkpoint)!: save every run as resumable JSON checkpoints* |
| **Doc time** | 24-Dec-2026 10:08:27 |

## Overview

Tells whether a value survives a JSON round trip unchanged: `None`, a `bool`, `int`, `float` or `str`, or a list of such values. Tuples are not JSON values (they come back as lists). Used by [`ParameterABC.to_json`](ParameterABC.md).

## Implementation

```python
def _is_json_value(value: Any) -> bool:
    if value is None or isinstance(value, (bool, int, float, str)):
        return True
    return isinstance(value, list) and all(_is_json_value(v) for v in value)
```
