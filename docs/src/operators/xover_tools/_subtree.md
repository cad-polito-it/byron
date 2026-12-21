# _subtree

Private function, defined in `src/byron/operators/xover_tools.py`.

## Overview

Returns the nodes of a subtree of the structure tree, in preorder and in phenotype order. Only `FRAMEWORK` edges are followed, never the `LINK` edges of the structural parameters, so the subtree never includes the targets of its references. The root need not be linked to `NODE_ZERO`.

Used by the crossovers between macro bunches of `src/byron/operators/macro_bunch_xovers.py` (`macro_bunch_*`) and by the crossovers of `src/byron/operators/frame_xovers.py` (`swap_frame_*`), directly or through other helpers, and by the frame parameters of `src/byron/framework/parameter_structural_global.py` (`_copy_packed_tree`, `_mutate_packed_tree`).

## Pseudocode

```text
return list(select_nodes(G, within=root, include_zero=True))  # (1)
```

## Steps

1. Visit with `select_nodes` the subtree of the root, which is included, depth-first in phenotype order, and return the nodes as a list.
