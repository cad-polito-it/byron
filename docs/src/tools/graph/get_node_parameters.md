# get_node_parameters

Function.

| | |
| --- | --- |
| Source | `tools/graph.py` |
| Code last changed | `8394282`, 2026-12-21, version 0.8a2.dev0 (feat(tools)!: add a generic selector of genome nodes) |
| Page written | 2026-12-24 |

## Overview

Returns the parameters of all the macro instances, as pairs `(node, parameter)`. With `root`, only the parameters of its subtree, in the preorder of the structure tree; otherwise those of all the nodes, in the order of the genome (`order='genome'`). The nodes are selected with [`select_nodes`](../selector/select_nodes.md), including `NODE_ZERO`.

## Implementation

```python
def get_node_parameters(G: nx.classes.MultiDiGraph, root: int | None = None) -> list[tuple]:
    if root is None:
        nodes = select_nodes(G, parameter=ParameterABC, include_zero=True, order='genome')
    else:
        nodes = select_nodes(G, parameter=ParameterABC, within=root, include_zero=True)
    return [(n, p) for n in nodes for p in G.nodes[n].values() if isinstance(p, ParameterABC)]
```
