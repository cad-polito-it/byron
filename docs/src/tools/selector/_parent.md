# _parent

| 🖌️ |  |
| --- | --- |
| **Source** | [`tools/selector.py`](https://github.com/cad-polito-it/byron/blob/alpha/src/byron/tools/selector.py) |
| **Code time** | 21-Dec-2026 12:17:15 |
| **Commit** | [`8394282`](https://github.com/cad-polito-it/byron/commit/8394282835a1ac6dddeb7626d975030927ea4dd5) *feat(tools)!: add a generic selector of genome nodes* |
| **Doc time** | 25-Dec-2026 18:44:14 |

## Overview

Returns the parent of a node in the syntactic tree (the source of its `SYNTAX` in-edge), or `None` for a root. Used by [`_preorder`](_preorder.md).

## Implementation

```python
def _parent(G: nx.MultiDiGraph, node: int) -> int | None:
    return next((u for u, _, t in G.in_edges(node, data='_type') if t == SYNTAX), None)
```
