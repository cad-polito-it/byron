> This file is part of [**Byron v0.8**](https://pypi.org/project/byron/)\
> Copyright ©️ 2023-26 Giovanni Squillero and Alberto Tonda\
> SPDX-License-Identifier: [Apache-2.0](https://opensource.org/license/apache-2-0/)

# discard_useless_components

Function, defined in `src/byron/tools/graph.py`.

## Overview

Removes from a genome the nodes that are neither in the body of the individual (the first subtree of `NODE_ZERO`) nor in a subtree that the body reaches, directly or indirectly, through references. It is a second implementation of `Individual.discard_useless_components`, which is the one actually used; this one is exported but unused (L12).

## Pseudocode

```text
H  ← graph of all edges of G, where NODE_ZERO keeps only its first edge          # (1)
HF ← graph of the FRAMEWORK edges of G, where NODE_ZERO keeps only its first edge  # (1)
remove from G the nodes not in H                                                 # (2)
while D ← descendants(H, 0) − descendants(HF, 0) is not empty:                   # (3)
    for n in sorted(D):                                                          # (3)
        t ← the root of n's framework tree, if n ∈ HF, else n                   # (4)
        add edge 0 → t to H and HF                                               # (4)
remove from G the nodes of H not reachable from 0 in H                           # (5)
```

## Steps

1. Build two auxiliary multigraphs from the edges of `G`, one with all the edges and one with the `FRAMEWORK` edges only. In both, `NODE_ZERO` keeps only the edge to its first successor in `G`, i.e., the body; the subtrees hung from `NODE_ZERO` by global references are detached.
2. Remove from `G` the nodes that are not in `H`, i.e., that have no edge at all.
3. Find the nodes reachable from `NODE_ZERO` through any edge but not through `FRAMEWORK` edges: these are reached only through references.
4. For each of them, in sorted order, pick a "tree parent": the root of its framework tree, i.e., the only element of its framework ancestors and itself with no framework parent other than `NODE_ZERO`, or the node itself if it has no framework edge. Connect it to `NODE_ZERO` in both auxiliary graphs, and repeat until every node reachable from `NODE_ZERO` is also reachable through the framework. Before 18-Dec-2026 the tree parent was an arbitrary element of a set, so the order of the subtrees depended on how the sets were built (known bug L12).
5. Remove from `G` the nodes of `H` that are not reachable from `NODE_ZERO`. The edges of `G` are not changed, so the subtrees that survive keep their original `FRAMEWORK` edges from `NODE_ZERO`.
