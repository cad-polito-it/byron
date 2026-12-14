# set_successors_order

Function, defined in `/src/byron/tools/graph.py`.

## Overview

Reorders the children of a node in the structure tree, by removing all its `FRAMEWORK` edges and adding them back in the given order. `new_order` must contain exactly the current children. Only the adjacency of the graph changes: the structure tree used for dumping sorts the edges by node id, and cloning rebuilds the adjacency, so the order is not honored downstream (PROBLEMS.md H5).

## Pseudocode

```text
assert new_order is a Sequence                                                 # (1)
current ← [(u, v, k) | FRAMEWORK edges out of ref.node]                        # (2)
assert all k = 0                                                               # (2)
assert {v of current} = set(new_order)                                         # (2)
for (u, v, k) in current:                                                      # (3)
    attributes[(u, v)] ← G.edges[u, v, k];  remove edge (u, v, k)              # (3)
for v in new_order:                                                            # (4)
    add edge ref.node → v with attributes[(u, v)]                              # (4) (u, v) left over from (3)
```

## Steps

1. In paranoia mode, check that `new_order` is a `Sequence`.
2. Collect the outgoing `FRAMEWORK` edges of the node. In paranoia mode, check that all of them have key 0 (no node has two framework edges to the same child) and that their targets are exactly the nodes in `new_order`; a crossover that breaks this raises `AssertionError`, which is not an operator failure (known bug C1).
3. Save the attributes of each edge and remove it.
4. Add an edge from the node to each child in the new order. The attributes are looked up with the `(u, v)` left over from the previous loop, so every new edge gets the attributes of the last edge removed; since all of them are `{_type: FRAMEWORK}`, the result is the same.
