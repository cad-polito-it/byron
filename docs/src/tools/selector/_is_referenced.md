# _is_referenced

Function.

| | |
| --- | --- |
| Source | `tools/selector.py` |
| Code last changed | `8394282`, 2026-12-21, version 0.8a2.dev0 (feat(tools)!: add a generic selector of genome nodes) |
| Page written | 2026-12-24 |

## Overview

Tells whether a node is the target of a reference, i.e., has a `LINK` in-edge. Used by [`select_nodes`](select_nodes.md).

## Implementation

```python
def _is_referenced(G: nx.MultiDiGraph, node: int) -> bool:
    return any(t == LINK for _, _, t in G.in_edges(node, data='_type'))
```
