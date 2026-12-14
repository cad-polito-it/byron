# NodeView.node_type

Property of `NodeView`, defined in `/src/byron/classes/node_view.py`.

## Overview

The kind of the node, the `_type` attribute: `macro` or `frame`. Despite the annotation, it is a string, not a type.

## Pseudocode

```text
return G.nodes[node]._type  # (1)
```

## Steps

1. Return the `_type` attribute of the node.
