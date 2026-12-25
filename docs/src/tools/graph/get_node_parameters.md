# get_node_parameters

| 🖌️ |  |
| --- | --- |
| **Source** | [`tools/graph.py`](https://github.com/cad-polito-it/byron/blob/alpha/src/byron/tools/graph.py) |
| **Code time** | 21-Dec-2026 12:17:15 |
| **Commit** | [`8394282`](https://github.com/cad-polito-it/byron/commit/8394282835a1ac6dddeb7626d975030927ea4dd5) *feat(tools)!: add a generic selector of genome nodes* |
| **Doc time** | 25-Dec-2026 18:44:14 |

## Overview

Returns the parameters of all the macro instances, as pairs `(node, parameter)`. With `root`, only the parameters of its subtree, in the preorder of the syntactic tree; otherwise those of all the nodes, in the order of the genome (`order='genome'`). The nodes are selected with [`select_nodes`](../selector/select_nodes.md), including `NODE_ZERO`.

## Implementation

```python
def get_node_parameters(G: nx.classes.MultiDiGraph, root: int | None = None) -> list[tuple]:
    if root is None:
        nodes = select_nodes(G, parameter=ParameterABC, include_zero=True, order='genome')
    else:
        nodes = select_nodes(G, parameter=ParameterABC, within=root, include_zero=True)
    return [(n, p) for n in nodes for p in G.nodes[n].values() if isinstance(p, ParameterABC)]
```
