# _is_compressed

| 🖌️ |  |
| --- | --- |
| **Source** | [`classes/jsonable.py`](https://github.com/cad-polito-it/byron/blob/alpha/src/byron/classes/jsonable.py) |
| **Code time** | 13-Dec-2026 15:00:35 |
| **Commit** | [`e44a049`](https://github.com/cad-polito-it/byron/commit/e44a049fd900e1d86d6cdfc0b12b34b3797fcbe2) *feat(checkpoint)!: save every run as resumable JSON checkpoints* |
| **Doc time** | 24-Dec-2026 10:08:27 |

## Overview

Checks whether a file is compressed, from its name: it ends with `.gz`. Used by [`Jsonable.save_status`](Jsonable.md) and `load_status`.

## Implementation

```python
def _is_compressed(filepath: Path) -> bool:
    return filepath.name.endswith('.gz')
```
