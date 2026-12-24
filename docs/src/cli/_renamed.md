# _renamed

Function.

| | |
| --- | --- |
| Source | `cli.py` |
| Code last changed | `d4a1383`, 2026-12-20, version 0.8a2.dev0 (feat(cli)!: export sources, forests or LGP figures with -f, normalizing ids) |
| Page written | 2026-12-24 |

## Overview

Returns a phenotype with its nodes renamed, e.g., `n92780` to `n4`: the dump names a node `n` and its id; only the names of the nodes of the individual are changed, in one pass, and the others are left as they are. Used by [`export`](export.md).

## Implementation

```python
def _renamed(text: str, ids: dict[int, int]) -> str:
    return re.sub(r'\bn(\d+)\b', lambda m: f'n{ids.get(int(m[1]), m[1])}', text)
```
