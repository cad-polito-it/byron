# discard_useless_components

Function, defined in `/src/byron/tools/graph.py`.

## Overview

Removes from a genome the nodes that are neither in the body of the individual (the first subtree of `NODE_ZERO`) nor in a subtree that the body reaches, directly or indirectly, through references. It is a second implementation of `Individual.discard_useless_components`, which is the one actually used; this one is exported but unused, and picks an arbitrary ancestor as "tree parent" (PROBLEMS.md L12).

## Pseudocode

```text
H  ← graph of all edges of G, where NODE_ZERO keeps only its first edge          # (1)
HF ← graph of the FRAMEWORK edges of G, where NODE_ZERO keeps only its first edge  # (1)
remove from G the nodes not in H                                                 # (2)
while D ← descendants(H, 0) − descendants(HF, 0) is not empty:                   # (3)
    for n in D:                                                                  # (3)
        t ← any element of ancestors(HF, n) ∪ {n} if n ∈ HF, else n              # (4)
        add edge 0 → t to H and HF                                               # (4)
remove from G the nodes of H not reachable from 0 in H                           # (5)
```

## Steps

1. Build two auxiliary multigraphs from the edges of `G`, one with all the edges and one with the `FRAMEWORK` edges only. In both, `NODE_ZERO` keeps only the edge to its first successor in `G`, i.e., the body; the subtrees hung from `NODE_ZERO` by global references are detached.
2. Remove from `G` the nodes that are not in `H`, i.e., that have no edge at all.
3. Find the nodes reachable from `NODE_ZERO` through any edge but not through `FRAMEWORK` edges: these are reached only through references.
4. For each of them, pick a "tree parent": an arbitrary element of the set made of its framework ancestors and itself (the set has no order, so it is not necessarily the root of its subtree), or the node itself if it has no framework edge. Connect it to `NODE_ZERO` in both auxiliary graphs, and repeat until every node reachable from `NODE_ZERO` is also reachable through the framework.
5. Remove from `G` the nodes of `H` that are not reachable from `NODE_ZERO`. The edges of `G` are not changed, so the subtrees that survive keep their original `FRAMEWORK` edges from `NODE_ZERO`.
