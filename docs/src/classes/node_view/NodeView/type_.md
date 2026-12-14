# NodeView.type_

Property of `NodeView`, defined in `/src/byron/classes/node_view.py`.

## Overview

The class of the syntactic element of the node, i.e., the frame or macro type defined in the grammar. It is shown in the debug comments of dumps.

## Pseudocode

```text
return class(G.nodes[node]._selement)  # (1)
```

## Steps

1. Return the class of the node's `_selement`.
