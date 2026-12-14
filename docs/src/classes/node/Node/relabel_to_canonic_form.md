# Node.relabel_to_canonic_form

Static method of `Node`, defined in `/src/byron/classes/node.py`.

## Overview

Returns a copy of a genome whose nodes are labeled `0, 1, 2, …` in graph order, with the structural parameters re-fastened to the copy. It is used to build the canonic representation of an individual, so that two individuals with the same structure get the same labels in their dumps. The old label of each node is kept in its `%old_label` attribute.

## Pseudocode

```text
labels ← {k: Node(i) for (i, k) in enumerate(G.nodes)}           # (1)
G' ← relabel_nodes(G, labels, copy = True)                       # (2)
for (k, v) in labels: G'.nodes[v]['%old_label'] ← k              # (3)
fasten_subtree_parameters(NodeReference(G', NODE_ZERO))          # (4)
return G'                                                        # (5)
```

## Steps

1. Map the nodes, in graph order, to `Node(0)`, `Node(1)`, …; `NODE_ZERO` comes first and stays 0. The global counter is not touched.
2. Build a relabeled copy of the graph. The node and edge attribute dictionaries are copied, but the objects in them (selements and parameters) are shared with the original.
3. Store the old id of each node in its `%old_label` attribute.
4. Re-fasten the structural parameters of the copy. Since the parameter objects are shared, this re-binds them to the copy, and the original graph's references now point into the copy: the caller is expected to use the copy only (e.g., a temporary clone).
5. Return the copy.
