# _load

| 🖌️ |  |
| --- | --- |
| **Source** | [`cli.py`](https://github.com/cad-polito-it/byron/blob/alpha/src/byron/cli.py) |
| **Code time** | 27-Dec-2026 16:03:12 |
| **Commit** | [`7494224`](https://github.com/cad-polito-it/byron/commit/7494224b9b71c142c5263060da970ba593dcb94b) *feat(python): make Byron compatible with Python 3.13* (plus uncommitted changes) |
| **Doc time** | 27-Dec-2026 16:03:12 |

## Overview

Returns a file, of the given format, and its data, or fails. Without a name it is the most recent one in the current directory ([`_find`](_find.md)), and the others are logged (DEBUG) as ignored. Used by all the actions.

## Pseudocode

```text
if no file is given: found ← _find(format); if ∅: fail; log the others; return the first
if the file does not exist, or _read finds another format: fail
return file, data
```

## Implementation

```python
def _load(file: Path | None, format_: str = POPULATION_FORMAT) -> tuple[Path, dict]:
    # NOTE[GX]: the default is the most recent file in the current directory,
    # the ignored ones are logged, at DEBUG (27-dec-2026)
    type_ = _TYPES[format_]
    if file is None:
        found = _find(format_)
        if not found:
            _fail(f"No {type_} found: expected a file in the current directory — or name it with '--file'")
        for ignored, _ in found[1:]:
            byron_logging.debug("Ignoring %s: older than %s", ignored, found[0][0])
        return found[0]
    if not file.exists():
        _fail(f"No such file {file}: expected a file of type '{type_}'")
    data = _read(file, format_)
    if data is None:
        _fail(f"Not a file of type '{type_}': {file}: expected format {format_!r}")
    assert data is not None
    return file, data
```
