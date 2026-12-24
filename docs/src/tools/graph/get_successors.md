# get_successors

Function.

| | |
| --- | --- |
| Source | `tools/graph.py` |
| Code last changed | `e378dc9`, 2024-08-11, version 0.8a1.dev54 (feat: Rewrite global_reference) |
| Page written | 2026-12-24 |

## Overview

Returns the children of a node in the structure tree: the targets of its out-edges of type `FRAMEWORK`, in the order of the adjacency of the genome. Used by most of the tools of this module.

## Implementation

```python
def get_successors(ref: NodeReference) -> tuple[int]:
    G = ref.graph
    return tuple(v for u, v, d in G.out_edges(ref.node, data='_type') if d == FRAMEWORK)
```
