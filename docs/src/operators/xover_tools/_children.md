# _children

> **OUTDATED:** the code changed after this note was written. Run `/describe-function _children` to update it.

Private function, defined in `src/byron/operators/xover_tools.py`.

## Overview

Returns the children of a node in the structure tree, in the order of the phenotype, which is the order of the `FRAMEWORK` edges (see `get_structure` and `set_successors_order`).

Used by the crossovers between macro bunches of `src/byron/operators/macro_bunch_xovers.py` (`macro_bunch_*`) and by the crossovers of `src/byron/operators/frame_xovers.py` (`swap_frame_*`), directly or through other helpers, and by the frame parameters of `src/byron/framework/parameter_structural_global.py` (`_mutate_packed_tree`).

## Pseudocode

```text
return list(get_successors(node))                                          # (1)
```

## Steps

1. Take the targets of the outgoing `FRAMEWORK` edges, in the order of the edges. Before 18-Dec-2026 they were sorted by id, which was the order of the dump then (H5).
