> This file is part of [**Byron v0.8**](https://pypi.org/project/byron/)\
> Copyright ©️ 2023-26 Giovanni Squillero and Alberto Tonda\
> SPDX-License-Identifier: [Apache-2.0](https://opensource.org/license/apache-2-0/)

# Node.relabel_to_canonic_form

Static method of `Node`, defined in `src/byron/classes/node.py`.

## Overview

Returns a copy of a genome whose nodes are labeled `0, 1, 2, …` in the order of the phenotype, with the structural parameters re-fastened to the copy. It is used to build the canonic representation of an individual, so that two individuals with the same structure get the same labels in their dumps. The order of the edges, and thus of the children, is kept. The old label of each node is kept in its `%old_label` attribute.

## Pseudocode

```text
O ← dfs_preorder(get_structure(G), NODE_ZERO) if NODE_ZERO ∈ G else []   # (1)
O ← O + [n ∈ G.nodes | n ∉ O]                                           # (1)
labels ← {k: Node(i) for (i, k) in enumerate(O)}                         # (2)
H ← empty graph with the nodes Node(0), Node(1), …                       # (3)
G' ← _relabel_nodes_ordered(G, labels, H)                                        # (3)
for (k, v) in labels: G'.nodes[v]['%old_label'] ← k                      # (4)
fasten_subtree_parameters(NodeReference(G', NODE_ZERO))                  # (5)
return G'                                                                # (6)
```

## Steps

1. List the nodes in the depth-first preorder of the structure tree from `NODE_ZERO`, i.e., in the order in which the dump writes them, then the nodes that the tree does not reach, if any, in graph order. Before 18-Dec-2026 the nodes were listed in graph order, which was the order of the dump only while the dump sorted the children by id (H5).
2. Map them to `Node(0)`, `Node(1)`, …; `NODE_ZERO` comes first and stays 0. The global counter is not touched.
3. Build a relabeled copy of the graph with `_relabel_nodes_ordered`, into a new graph that already holds the new labels in order, so that the copy lists its nodes by label. The node and edge attribute dictionaries are copied, but the objects in them (selements and parameters) are shared with the original.
4. Store the old id of each node in its `%old_label` attribute.
5. Re-fasten the structural parameters of the copy. Since the parameter objects are shared, this re-binds them to the copy, and the original graph's references now point into the copy: the caller is expected to use the copy only (e.g., a temporary clone).
6. Return the copy.
