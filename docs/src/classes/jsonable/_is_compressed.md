# _is_compressed

Function.

| | |
| --- | --- |
| Source | `classes/jsonable.py` |
| Code last changed | `e44a049`, 2026-12-13, version 0.8a1.dev67 (feat(checkpoint)!: save every run as resumable JSON checkpoints) |
| Page written | 2026-12-24 |

## Overview

Checks whether a file is compressed, from its name: it ends with `.gz`. Used by [`Jsonable.save_status`](Jsonable.md) and `load_status`.

## Implementation

```python
def _is_compressed(filepath: Path) -> bool:
    return filepath.name.endswith('.gz')
```
