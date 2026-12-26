# _read

| 🖌️ |  |
| --- | --- |
| **Source** | [`cli.py`](https://github.com/cad-polito-it/byron/blob/alpha/src/byron/cli.py) |
| **Code time** | 20-Dec-2026 22:14:30 |
| **Commit** | [`dc9183f`](https://github.com/cad-polito-it/byron/commit/dc9183f2923569cb46d550cc59f718f90e361961) *feat(cli): add the byron command to list, show and export checkpoints* |
| **Doc time** | 24-Dec-2026 10:08:27 |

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
    # NOTE[GX]: Required for Python 3.13 compatibility (26-dec-2026)
    except (OSError, ValueError, EOFError):
        return None
    # [step 3]
    return data if isinstance(data, dict) and data.get('format') == POPULATION_FORMAT else None
```
