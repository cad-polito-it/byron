# _parent

Function.

| | |
| --- | --- |
| Source | `tools/selector.py` |
| Code last changed | `8394282`, 2026-12-21, version 0.8a2.dev0 (feat(tools)!: add a generic selector of genome nodes) |
| Page written | 2026-12-24 |

## Overview

Returns the parent of a node in the structure tree (the source of its `FRAMEWORK` in-edge), or `None` for a root. Used by [`_preorder`](_preorder.md).

## Implementation

```python
def _parent(G: nx.MultiDiGraph, node: int) -> int | None:
    return next((u for u, _, t in G.in_edges(node, data='_type') if t == FRAMEWORK), None)
```
