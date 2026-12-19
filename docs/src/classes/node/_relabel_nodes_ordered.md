> This file is part of [**Byron v0.8**](https://pypi.org/project/byron/)\
> Copyright ©️ 2023-26 Giovanni Squillero and Alberto Tonda\
> SPDX-License-Identifier: [Apache-2.0](https://opensource.org/license/apache-2-0/)

# _relabel_nodes_ordered

Private function, defined in `src/byron/classes/node.py`.

## Overview

Relabels the nodes of a genome, keeping the order of the nodes and of the edges, and thus the order of the children of each node in the structure tree (see `set_successors_order`). `nx.relabel_nodes` keeps it only when it makes a copy: in place, it removes and re-adds each relabeled node, which moves its edge to the end of the adjacency of its parent. The relabeled genome goes into `H`: `G` itself to relabel in place, or an empty graph to get a copy. Nodes that are not in `mapping` keep their label.

## Pseudocode

```text
N ← [(mapping(n), d) | (n, d) ∈ nodes of G]                              # (1)
E ← [(mapping(u), mapping(v), k, d) | (u, v, k, d) ∈ edges of G]         # (1)
if H is G: remove all the nodes of G                                     # (2)
else: copy the graph attributes of G into H                             # (2)
add N, then E, to H                                                      # (3)
return H                                                                 # (4)
```

## Steps

1. List the nodes with their attributes, and the edges with their keys and attributes, in the order of `G`: node by node, and for each node in the order of its out-edges. A node not in `mapping` keeps its label.
2. To relabel in place, empty `G`, which keeps its graph attributes. To copy, give `H` the graph attributes of `G`, as `nx.relabel_nodes` does: a shallow copy, so the set of the attribute providers is shared.
3. Add the nodes, then the edges, in the same order. Nodes already in `H` keep their place, which lets the caller choose the order of the nodes of a copy. The attribute dictionaries are new, but the objects in them, such as selements and parameters, are shared. The keys of the edges are kept, so the structural parameters find their `LINK` edges again once fastened.
4. Return `H`.
