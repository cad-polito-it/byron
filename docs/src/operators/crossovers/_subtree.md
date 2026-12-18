# _subtree

Private function, defined in `src/byron/operators/crossovers.py`.

## Overview

Returns the nodes of a subtree of the structure tree, in preorder and in phenotype order. Only `FRAMEWORK` edges are followed, never the `LINK` edges of the structural parameters, so the subtree never includes the targets of its references.

Used by the genetic operators `bunch_onepoint_crossover`, `subtree_crossover` and `swap_selement`, directly or through other helpers.

## Pseudocode

```text
nodes ← [];  stack ← [root]                                                # (1)
while stack:                                                               # (2)
    n ← pop(stack);  append n to nodes                                    # (2)
    push the children of n (_children), last first                        # (3)
return nodes                                                               # (4)
```

## Steps

1. Start from the root.
2. Visit the nodes depth-first.
3. Push the children in reverse order, so that they are visited in phenotype order.
4. Return the visited nodes.
