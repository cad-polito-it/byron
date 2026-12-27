# _comment

| 🖌️ |  |
| --- | --- |
| **Source** | [`cli.py`](https://github.com/cad-polito-it/byron/blob/alpha/src/byron/cli.py) |
| **Code time** | 27-Dec-2026 16:03:12 |
| **Commit** | [`7494224`](https://github.com/cad-polito-it/byron/commit/7494224b9b71c142c5263060da970ba593dcb94b) *feat(python): make Byron compatible with Python 3.13* (plus uncommitted changes) |
| **Doc time** | 27-Dec-2026 16:03:12 |

## Overview

Returns the symbol of the comments in the programs of a file of problems, for `--reason embed`: the one that the file holds, or, in an older file, the one at the beginning of the header. Fails if neither is there. Used by [`export`](export.md).

## Implementation

```python
def _comment(data: dict, phenotype: str) -> str:
    if data.get('comment'):
        return data['comment']
    # an older file does not hold it, but the header is a comment
    match = re.match(r'\s*(\S+)\s+Automagically written by Byron', phenotype)
    if match is None:
        _fail("Unknown comment symbol: expected a file that holds it, or its header — use '--reason txt'")
    assert match is not None
    return match[1]
```
