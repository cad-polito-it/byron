# NodeView.children

Property of `NodeView`, defined in `/src/byron/classes/node_view.py`.

## Overview

The `NodeView`s of the children of the node in the structure tree, in the adjacency order of the genome. It is recomputed at every access.

## Pseudocode

```text
return [NodeView(NodeReference(G, v)) for (u, v, t) in out_edges(node) if t = FRAMEWORK]  # (1)
```

## Steps

1. Return a view of the target of every outgoing `FRAMEWORK` edge.
