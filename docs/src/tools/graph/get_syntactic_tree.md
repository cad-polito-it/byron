# get_syntactic_tree

| 🖌️ |  |
| --- | --- |
| **Source** | [`tools/graph.py`](https://github.com/cad-polito-it/byron/blob/alpha/src/byron/tools/graph.py) |
| **Code time** | 25-Dec-2026 17:14:01 |
| **Commit** | [`f7298b6`](https://github.com/cad-polito-it/byron/commit/f7298b6b7caf7a1d689a4b83dcf1e77c1da2ce71) *fix(graph): honor the order of the children everywhere (H5) (plus uncommitted changes)* |
| **Doc time** | 25-Dec-2026 17:14:01 |

## Overview

Returns the syntactic tree of a genome, as a `DiGraph` of its `SYNTAX` edges; it might not be a tree, if the individual is not valid. The children of each node are in the order of the `SYNTAX` edges in the adjacency of the genome (see [`set_successors_order`](set_successors_order.md)). The graph is cached (by [`_mk_digraph_cached`](_mk_digraph_cached.md)) and shared by all the callers: it must not be modified.

## Pseudocode

```text
nodes ← the nodes of G                                            # [1]
edges ← the SYNTAX edges of G, in the order of the adjacency      # [2]
return _mk_digraph_cached(nodes, edges)                           # [3]
```

## Known bugs

- **L30** (Low): it hashes all the nodes and all the edges on every call before hitting its cache.

## Implementation

```python
def get_syntactic_tree(G: nx.MultiDiGraph) -> nx.DiGraph:
    # [step 1]
    nodes = tuple(G.nodes)
    # [step 2]
    edges = tuple((u, v) for u, v, k in G.edges(data='_type') if k == SYNTAX)
    # [step 3]
    tree = _mk_digraph_cached(nodes, edges)
    return tree
```
