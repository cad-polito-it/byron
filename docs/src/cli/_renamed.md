# _renamed

| 🖌️ |  |
| --- | --- |
| **Source** | [`cli.py`](https://github.com/cad-polito-it/byron/blob/alpha/src/byron/cli.py) |
| **Code time** | 20-Dec-2026 23:57:50 |
| **Commit** | [`d4a1383`](https://github.com/cad-polito-it/byron/commit/d4a13833d97a77b587bd03c1beca39881e57b571) *feat(cli)!: export sources, forests or LGP figures with -f, normalizing ids* |
| **Doc time** | 24-Dec-2026 10:08:27 |

## Overview

Returns a phenotype with its nodes renamed, e.g., `n92780` to `n4`: the dump names a node `n` and its id; only the names of the nodes of the individual are changed, in one pass, and the others are left as they are. Used by [`_program`](_program.md).

## Implementation

```python
def _renamed(text: str, ids: dict[int, int]) -> str:
    return re.sub(r'\bn(\d+)\b', lambda m: f'n{ids.get(int(m[1]), m[1])}', text)
```
