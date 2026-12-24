# get_structure

Function.

| | |
| --- | --- |
| Source | `tools/graph.py` |
| Code last changed | `f7298b6`, 2026-12-18, version 0.8a1.dev68 (fix(graph): honor the order of the children everywhere (H5)) |
| Page written | 2026-12-24 |

## Overview

Returns the framework of a genome, as a `DiGraph` of its `FRAMEWORK` edges; it might be a tree or not. The children of each node are in the order of the `FRAMEWORK` edges in the adjacency of the genome (see [`set_successors_order`](set_successors_order.md)). The graph is cached (by [`_mk_digraph_cached`](_mk_digraph_cached.md)) and shared by all the callers: it must not be modified.

## Pseudocode

```text
nodes ← sorted nodes of G                                         # [1]
edges ← the FRAMEWORK edges of G, in the order of the adjacency   # [2]
return _mk_digraph_cached(nodes, edges)                           # [3]
```

## Known bugs

- **L30** (Low): it sorts all the nodes, and hashes them with all the edges, on every call before hitting its cache.

## Implementation

```python
def get_structure(G: nx.MultiDiGraph) -> nx.DiGraph:
    # [step 1]
    nodes = tuple(sorted(G.nodes))
    # [step 2]
    edges = tuple((u, v) for u, v, k in G.edges(data='_type') if k == FRAMEWORK)
    # [step 3]
    tree = _mk_digraph_cached(nodes, edges)
    return tree
```
