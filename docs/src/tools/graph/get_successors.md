# get_successors

Function, defined in `/src/byron/tools/graph.py`.

## Overview

Returns the children of a node in the structure tree, i.e., the targets of its outgoing `FRAMEWORK` edges, in the order of the adjacency of the genome. `LINK` edges (references) are ignored.

## Pseudocode

```text
return tuple(v for (u, v, t) in out_edges(G, ref.node) if t = FRAMEWORK)  # (1)
```

## Steps

1. Scan the outgoing edges of `ref.node` in `ref.graph` and return, as a tuple, the targets of those whose `_type` is `FRAMEWORK`. The order is the insertion order of the edges, which `set_successors_order` can change; the structure tree used for dumping, though, sorts them by node id (PROBLEMS.md H5).
