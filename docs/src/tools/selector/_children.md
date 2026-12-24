# _children

| 🖌️ |  |
| --- | --- |
| **Source** | [`tools/selector.py`](https://github.com/cad-polito-it/byron/blob/alpha/src/byron/tools/selector.py) |
| **Code time** | 21-Dec-2026 12:17:15 |
| **Commit** | [`8394282`](https://github.com/cad-polito-it/byron/commit/8394282835a1ac6dddeb7626d975030927ea4dd5) *feat(tools)!: add a generic selector of genome nodes* |
| **Doc time** | 24-Dec-2026 10:08:27 |

## Overview

Returns the children of a node in the structure tree (the targets of its `FRAMEWORK` out-edges), in phenotype order. Used by [`_preorder`](_preorder.md).

## Implementation

```python
def _children(G: nx.MultiDiGraph, node: int) -> list[int]:
    return [v for _, v, t in G.out_edges(node, data='_type') if t == FRAMEWORK]
```
