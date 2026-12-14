# NodeView.make

Static method of `NodeView`, defined in `/src/byron/classes/node_view.py`.

## Overview

A convenience constructor: builds a view from a graph and a node id, converting the id to a `Node`.

## Pseudocode

```text
return NodeView(NodeReference(G, Node(n)))  # (1)
```

## Steps

1. Wrap `n` in a `Node` (without touching the global counter), build the reference and return a view of it.
