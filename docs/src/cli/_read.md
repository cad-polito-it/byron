# _read

| 🖌️ |  |
| --- | --- |
| **Source** | [`cli.py`](https://github.com/cad-polito-it/byron/blob/alpha/src/byron/cli.py) |
| **Code time** | 27-Dec-2026 15:26:26 |
| **Commit** | [`7494224`](https://github.com/cad-polito-it/byron/commit/7494224b9b71c142c5263060da970ba593dcb94b) *feat(python): make Byron compatible with Python 3.13* (plus uncommitted changes) |
| **Doc time** | 27-Dec-2026 15:26:26 |

## Overview

Returns the data of a checkpoint file, or `None` if the file is not one: the name must end with `.json` or `.json.gz`, the file must exist and be readable ([`Jsonable.load_status`](../classes/jsonable/Jsonable.md)), and its `format` must be the population format (`POPULATION_FORMAT`), or the one given. Used by [`_find`](_find.md) and [`_load`](_load.md).

## Pseudocode

```text
if the name has no known suffix ∨ the file does not exist: return None     # [1]
try: data ← Jsonable.load_status(path); on OSError, ValueError, EOFError, zlib.error: return None   # [2]
return data if it is a dict with the format, else None          # [3]
```

## Implementation

```python
def _read(path: Path, format_: str = POPULATION_FORMAT) -> dict | None:
    # [step 1]
    if not path.name.endswith(SUFFIXES) or not path.is_file():
        return None
    # [step 2]
    try:
        data = Jsonable.load_status(path)
    # NOTE[CC]: a corrupt .gz raises zlib.error, which stopped the listing
    # (27-dec-2026)
    # NOTE[GX]: Required for Python 3.13 compatibility (26-dec-2026)
    except (OSError, ValueError, EOFError, zlib.error):
        return None
    # [step 3]
    return data if isinstance(data, dict) and data.get('format') == format_ else None
```
