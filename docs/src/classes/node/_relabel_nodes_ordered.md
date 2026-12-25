# _relabel_nodes_ordered

| 🖌️ |  |
| --- | --- |
| **Source** | [`classes/node.py`](https://github.com/cad-polito-it/byron/blob/alpha/src/byron/classes/node.py) |
| **Code time** | 18-Dec-2026 18:33:57 |
| **Commit** | [`f7298b6`](https://github.com/cad-polito-it/byron/commit/f7298b6b7caf7a1d689a4b83dcf1e77c1da2ce71) *fix(graph): honor the order of the children everywhere (H5)* |
| **Doc time** | 25-Dec-2026 18:44:14 |

## Overview

Relabels the nodes of a genome keeping the order of the nodes and of the edges. The order of the edges in the adjacency of a node is the order of its children in the syntactic tree, which `nx.relabel_nodes` does not keep when it works in place. `H` is the graph that receives the relabeled genome: `G` itself to relabel in place, or an empty graph to get a copy; the attribute dictionaries are copied, but the objects in them are shared. Nodes not in the mapping keep their label. Returns `H`. Used by [`Node.reset_labels`](Node.md) and `Node.relabel_to_canonic_form`.

## Pseudocode

```text
nodes ← [(mapping(n), attributes)] in the order of G                              # [1]
edges ← [(mapping(u), mapping(v), key, attributes)] in the order of G              # [1]
if H is G: remove all the nodes of G; else: H.graph.update(G.graph)               # [2]
add the nodes, then the edges, to H                                               # [3]
return H                                                                          # [4]
```

## Implementation

```python
def _relabel_nodes_ordered(G: nx.MultiDiGraph, mapping: dict, H: nx.MultiDiGraph) -> nx.MultiDiGraph:
    # [step 1]
    nodes = [(mapping.get(n, n), d) for n, d in G.nodes(data=True)]
    edges = [(mapping.get(u, u), mapping.get(v, v), k, d) for u, v, k, d in G.edges(keys=True, data=True)]
    # [step 2]
    if H is G:
        G.remove_nodes_from(list(G.nodes))
    else:
        H.graph.update(G.graph)
    # [step 3]
    H.add_nodes_from(nodes)
    H.add_edges_from(edges)
    # [step 4]
    return H
```
