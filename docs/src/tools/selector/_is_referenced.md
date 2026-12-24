# _is_referenced

| 🖌️ |  |
| --- | --- |
| **Source** | [`tools/selector.py`](https://github.com/cad-polito-it/byron/blob/alpha/src/byron/tools/selector.py) |
| **Code time** | 21-Dec-2026 12:17:15 |
| **Commit** | [`8394282`](https://github.com/cad-polito-it/byron/commit/8394282835a1ac6dddeb7626d975030927ea4dd5) *feat(tools)!: add a generic selector of genome nodes* |
| **Doc time** | 24-Dec-2026 10:08:27 |

## Overview

Tells whether a node is the target of a reference, i.e., has a `LINK` in-edge. Used by [`select_nodes`](select_nodes.md).

## Implementation

```python
def _is_referenced(G: nx.MultiDiGraph, node: int) -> bool:
    return any(t == LINK for _, _, t in G.in_edges(node, data='_type'))
```
