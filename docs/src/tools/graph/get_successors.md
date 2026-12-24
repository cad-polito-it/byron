# get_successors

Function.

| | |
| --- | --- |
| Source | `tools/graph.py` |
| Code last changed | `ff19574`, 2026-12-24, version 0.8a2.dev0 (style(src): annotate and document the code, and keep the earlier fixes) |
| Page written | 2026-12-24 |

## Overview

Returns the children of a node in the structure tree: the targets of its out-edges of type `FRAMEWORK`, in the order of the adjacency of the genome. Used by most of the tools of this module.

## Implementation

```python
def get_successors(ref: NodeReference) -> tuple[int]:
    G = ref.graph
    return tuple(v for u, v, d in G.out_edges(ref.node, data='_type') if d == FRAMEWORK)
```
