# Node.reset_labels

Static method of `Node`, defined in `/src/byron/classes/node.py`.

## Overview

Relabels, in place, every node of a genome except `NODE_ZERO` with fresh ids from the global counter, and re-fastens the structural parameters to the new ids. It is used when an individual is cloned, so that the clone shares no node id with the original. The old label of each node is kept in its `%old_label` attribute.

## Pseudocode

```text
labels ← {k: Node() for k in G.nodes if k ≠ NODE_ZERO}           # (1)
relabel the nodes of G in place with labels                       # (2)
for (k, v) in labels: G.nodes[v]['%old_label'] ← k               # (3)
fasten_subtree_parameters(NodeReference(G, NODE_ZERO))           # (4)
```

## Steps

1. Draw a new id for every node but `NODE_ZERO`, in graph order.
2. Relabel the graph in place (`nx.relabel_nodes(..., copy=False)`). In-place relabeling removes and re-adds the nodes, so the adjacency order of the children of a node may change (PROBLEMS.md H5).
3. Store the old id of each node in its `%old_label` attribute.
4. Re-fasten all the structural parameters reachable from `NODE_ZERO` through the structure tree, so that they point to their new nodes.
