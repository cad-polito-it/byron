# _preorder

Function, defined in `src/byron/tools/selector.py`.

## Overview

Visits the subtree of a node depth-first, in preorder, with the children in phenotype order, and yields each node with its path: the elements from node zero, or from the root of a tree not linked to it, down to the node, both included. Without `keeps_path`, the path is empty, so that no tuple is built. Used by `select_nodes`.

## Pseudocode

```text
above ← ()                                                     # (1)
if keeps_path:                                                 # (1)
    above ← elements of the ancestors of root, from the top    # (1)
stack ← [(root, above)]                                        # (2)
while stack ≠ ∅:                                               # (2)
    node, above ← pop(stack)                                   # (3)
    path ← above + (element of node,) if keeps_path else above # (3)
    yield node, path                                           # (3)
    push (c, path) for c ∈ reversed(_children(node))           # (4)
```

## Steps

1. With `keeps_path`, climb from the root to the top of its tree with `_parent`, and keep the elements of the ancestors, from the top down.
2. Visit with an explicit stack, so that deep trees do not reach the recursion limit.
3. Pop a node, extend the path with its element, and yield both.
4. Push the children in reverse order, so that the first child is visited first.
