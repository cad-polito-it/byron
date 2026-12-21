# _parent

Function, defined in `src/byron/tools/selector.py`.

## Overview

The parent of a node in the structure tree, i.e., the source of its `FRAMEWORK` in-edge, or `None` for node zero and for the root of a subtree not linked yet. Used by `_preorder` to build the path above the root of a visit.

## Pseudocode

```text
return first u for (u, node, type) ∈ in_edges(node) if type = FRAMEWORK, else None  # (1)
```

## Steps

1. Return the source of the first `FRAMEWORK` edge that enters the node, or `None` if there is none.
