# _root_offsets

Private function, defined in `src/byron/operators/frame_xovers.py`.

## Overview

Returns the offsets of the targets of the local references of a node: for the key of each local reference (`_is_local_reference`) whose target is a sibling of the node, the position of the target among the siblings minus the position of the node, so -1 is the previous sibling and 0 the node itself. Only a macro has parameters, so the result is empty for a frame or a bunch. `_replace_subtree` applies these offsets to the copied root, so a swapped macro keeps the relative targets it had in its parent, as a jump to the next instruction does. Used by the genetic operators `swap_frame_*`, through `_swap_frame`.

## Pseudocode

```text
siblings ← _children(G, predecessor(node))                              # (1)
position ← {s: i for i, s in enumerate(siblings)}                       # (1)
return {k: position[p.value] − position[node]                           # (2)
        for (k, p) in the attributes of node                            # (2)
        if _is_local_reference(p) and p.value in position}              # (2)
```

## Steps

1. List the siblings of the node, the node included, in their order, and index their positions.
2. Map the key of every local reference of the node that points to a sibling to the offset of its target.
