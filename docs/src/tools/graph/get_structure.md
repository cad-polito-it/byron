> This file is part of [**Byron v0.8**](https://pypi.org/project/byron/)\
> Copyright ©️ 2023-26 Giovanni Squillero and Alberto Tonda\
> SPDX-License-Identifier: [Apache-2.0](https://opensource.org/license/apache-2-0/)

# get_structure

Function, defined in `src/byron/tools/graph.py`.

## Overview

Returns the structure tree of a genome: a `networkx.DiGraph` with all its nodes and only its `FRAMEWORK` edges, i.e., without the references. The edges keep the order of the adjacency of the genome, so the children of each node are in the order of their `FRAMEWORK` edges, the order that `set_successors_order` sets, and the order in which the phenotype writes them. The graph is cached on its nodes and edges, so it is shared by all callers with the same structure and must not be modified.

Used by the genetic operators `bunch_onepoint_crossover`, `subtree_crossover`, `swap_selement`, `random_individual` and `add_macro_to_bunch`, directly or through other helpers.

## Pseudocode

```text
nodes ← tuple(sorted(G.nodes))                                       # (1)
edges ← tuple((u, v) | FRAMEWORK edges of G, in adjacency order)     # (2)
return _mk_digraph_cached(nodes, edges)                              # (3)
```

## Steps

1. Sort the nodes, so that the argument is hashable and canonical; this costs time at every call (L30). The order of the nodes does not affect the order of the children.
2. Collect the `(u, v)` pairs of the `FRAMEWORK` edges, in the order of the adjacency of `G`: node by node, and for each node in the order of its out-edges. Before 18-Dec-2026 the pairs were sorted too, so the children were always in node-id order, whatever the adjacency, and every insertion or shuffle of the operators was lost in the dump (H5).
3. Build, or fetch from the cache, the directed graph with `_mk_digraph_cached`, which adds the edges in that order. Despite the name, the result is a tree only for a well-formed genome; the function doesn't check it.
