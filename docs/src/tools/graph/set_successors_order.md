> This file is part of [**Byron v0.8**](https://pypi.org/project/byron/)\
> Copyright ©️ 2023-26 Giovanni Squillero and Alberto Tonda\
> SPDX-License-Identifier: [Apache-2.0](https://opensource.org/license/apache-2-0/)

# set_successors_order

Function, defined in `src/byron/tools/graph.py`.

## Overview

Reorders the children of a node in the structure tree. The order of the `FRAMEWORK` edges in the adjacency of the genome is the order of the children everywhere: `get_structure` keeps it, so the dump writes the children in that order, and cloning, the canonic form and checkpoints preserve it. `new_order` must contain exactly the current children. The function removes all the out-edges of the node and adds them back, the children first, in the new order, then the other edges.

Used by the genetic operators `bunch_onepoint_crossover`, `subtree_crossover`, `add_macro_to_bunch`, `shuffle_macrobunch` and `shuffle_subsections`, directly or through other helpers.

## Pseudocode

```text
assert new_order is a Sequence                                                 # (1)
E ← [(u, v, k, d) | edges out of ref.node]                                     # (2)
assert all FRAMEWORK edges of E have k = 0                                     # (2)
assert sorted(FRAMEWORK targets of E) = sorted(new_order)                      # (2)
A ← {v: d | (u, v, k, d) ∈ E, d is FRAMEWORK}                                  # (3)
remove all the edges of E                                                      # (4)
for v in new_order: add edge ref.node → v, key 0, with A[v]                    # (5)
for (u, v, k, d) ∈ E if d is not FRAMEWORK: add edge u → v, key k, with d       # (6)
```

## Steps

1. In paranoia mode, check that `new_order` is a `Sequence`.
2. Collect all the outgoing edges of the node, with keys and attributes. In paranoia mode, check that the `FRAMEWORK` ones have key 0 (no node has two framework edges to the same child) and that their targets are exactly the nodes in `new_order`, each once.
3. Save the attributes of the `FRAMEWORK` edges by child.
4. Remove all the outgoing edges, the `LINK` ones too. A multigraph keeps a target in the adjacency of the node while any edge to it is left: had a `LINK` edge to a child survived, the child would have kept its old place.
5. Add a `FRAMEWORK` edge to each child, in the new order, with its old attributes.
6. Add back the other edges (the references), in their old order and with their keys, which the structural parameters use to find their edge.
