# _children

Function, defined in `src/byron/tools/selector.py`.

## Overview

The children of a node in the structure tree, in phenotype order, i.e., the targets of its `FRAMEWORK` out-edges in the order of the adjacency. Used by `_preorder`, hence by `select_nodes`; it is the same as `get_successors`, which the selector does not import, as `tools.graph` imports the selector.

## Pseudocode

```text
return [v for (node, v, type) ∈ out_edges(node) if type = FRAMEWORK]  # (1)
```

## Steps

1. Return, as a list, the targets of the out-edges of the node whose `_type` is `FRAMEWORK`, skipping the `LINK` edges of its references.
