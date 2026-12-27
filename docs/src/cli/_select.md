# _select

| 🖌️ |  |
| --- | --- |
| **Source** | [`cli.py`](https://github.com/cad-polito-it/byron/blob/alpha/src/byron/cli.py) |
| **Code time** | 27-Dec-2026 16:03:12 |
| **Commit** | [`7494224`](https://github.com/cad-polito-it/byron/commit/7494224b9b71c142c5263060da970ba593dcb94b) *feat(python): make Byron compatible with Python 3.13* (plus uncommitted changes) |
| **Doc time** | 27-Dec-2026 16:03:12 |

## Overview

Returns the individual named by the user, or fails: `number` is an id, as `i42` or `42`, or a position in the list, as `n1`. Used by [`export`](export.md) and [`export_image`](export_image.md).

## Implementation

```python
def _select(path: Path, records: list[_Record], number: str) -> _Record:
    match = re.fullmatch(r'([in]?)(\d+)', number.strip().lower())
    if match is None:
        _fail(f"Invalid individual {number!r}: expected an id, e.g. 'i42' or '42', or a number in the list, e.g. 'n1'")
        raise AssertionError  # never reached, _fail leaves
    value = int(match[2])
    if match[1] == 'n':
        chosen = records[value - 1] if 0 < value <= len(records) else None
    else:
        chosen = next((r for r in records if r.individual['id'] == value), None)
    if chosen is None:
        _fail(f"No individual {number!r} in {path}: expected one of those shown by '--list'")
    assert chosen is not None
    return chosen
```
