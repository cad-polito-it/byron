# _children

Function.

| | |
| --- | --- |
| Source | `tools/selector.py` |
| Code last changed | `8394282`, 2026-12-21, version 0.8a2.dev0 (feat(tools)!: add a generic selector of genome nodes) |
| Page written | 2026-12-24 |

## Overview

Returns the children of a node in the structure tree (the targets of its `FRAMEWORK` out-edges), in phenotype order. Used by [`_preorder`](_preorder.md).

## Implementation

```python
def _children(G: nx.MultiDiGraph, node: int) -> list[int]:
    return [v for _, v, t in G.out_edges(node, data='_type') if t == FRAMEWORK]
```
