# _read

Function.

| | |
| --- | --- |
| Source | `cli.py` |
| Code last changed | `dc9183f`, 2026-12-20, version 0.8a2.dev0 (feat(cli): add the byron command to list, show and export checkpoints) |
| Page written | 2026-12-24 |

## Overview

Returns the data of a checkpoint file, or `None` if the file is not one: the name must end with `.json` or `.json.gz`, the file must exist and be readable ([`Jsonable.load_status`](../classes/jsonable/Jsonable.md)), and its `format` must be the population format (`POPULATION_FORMAT`). Used by `_resolve`, [`_load`](_load.md) and [`list_checkpoints`](list_checkpoints.md).

## Pseudocode

```text
if the name has no known suffix ∨ the file does not exist: return None     # [1]
try: data ← Jsonable.load_status(path); on OSError, ValueError, EOFError: return None   # [2]
return data if it is a dict with the population format, else None          # [3]
```

## Implementation

```python
def _read(path: Path) -> dict | None:
    # [step 1]
    if not path.name.endswith(SUFFIXES) or not path.is_file():
        return None
    # [step 2]
    try:
        data = Jsonable.load_status(path)
    except OSError, ValueError, EOFError:
        return None
    # [step 3]
    return data if isinstance(data, dict) and data.get('format') == POPULATION_FORMAT else None
```
