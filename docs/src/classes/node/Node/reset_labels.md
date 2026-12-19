> This file is part of [**Byron v0.8**](https://pypi.org/project/byron/)\
> Copyright ©️ 2023-26 Giovanni Squillero and Alberto Tonda\
> SPDX-License-Identifier: [Apache-2.0](https://opensource.org/license/apache-2-0/)

# Node.reset_labels

Static method of `Node`, defined in `src/byron/classes/node.py`.

## Overview

Relabels, in place, every node of a genome except `NODE_ZERO` with fresh ids from the global counter, and re-fastens the structural parameters to the new ids. It is used when an individual is cloned, so that the clone shares no node id with the original. The order of the nodes and of the edges is kept, and with it the order of the children of each node. The old label of each node is kept in its `%old_label` attribute.

## Pseudocode

```text
labels ← {k: Node() for k in G.nodes if k ≠ NODE_ZERO}           # (1)
_relabel_nodes_ordered(G, labels, G)                                      # (2)
for (k, v) in labels: G.nodes[v]['%old_label'] ← k               # (3)
fasten_subtree_parameters(NodeReference(G, NODE_ZERO))           # (4)
```

## Steps

1. Draw a new id for every node but `NODE_ZERO`, in graph order.
2. Relabel the graph in place with `_relabel_nodes_ordered`, which rebuilds it with the nodes and the edges in their old order. Before 18-Dec-2026 it used `nx.relabel_nodes(..., copy=False)`, which removes and re-adds each node, moving it to the end of the adjacency of its parent, so the order of the children was lost (H5).
3. Store the old id of each node in its `%old_label` attribute.
4. Re-fasten all the structural parameters reachable from `NODE_ZERO` through the structure tree, so that they point to their new nodes.
