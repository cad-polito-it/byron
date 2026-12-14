# get_structure

Function, defined in `/src/byron/tools/graph.py`.

## Overview

Returns the structure tree of a genome: a `networkx.DiGraph` with all its nodes and only its `FRAMEWORK` edges, i.e., without the references. Nodes and edges are sorted before building the graph, and the graph is cached on them, so the order of the children is always the node-id order, whatever the adjacency of the genome (PROBLEMS.md H5). The returned graph is shared by all callers with the same structure and must not be modified.

## Pseudocode

```text
nodes ← tuple(sorted(G.nodes))                                       # (1)
edges ← tuple(sorted((u, v) | FRAMEWORK edges of G))                 # (1)
return _mk_digraph_cached(nodes, edges)                              # (2)
```

## Steps

1. Sort the nodes, and the `(u, v)` pairs of the `FRAMEWORK` edges. Sorting makes the arguments hashable and canonical, but costs time at every call (PROBLEMS.md L30).
2. Build, or fetch from the cache, the directed graph with `_mk_digraph_cached`. Despite the name, the result is a tree only for a well-formed genome; the function doesn't check it.
