# _context

Private function, defined in `src/byron/operators/xover_tools.py`.

## Overview

Returns the context of a node, the ClassPath that two bunches must share: the last `limit_context` classes of its TypePath, which runs from `MacroZero` down to the node itself (`NodeView.typepath`). With `limit_context` 1, it is the class of the node only; with 2, also the class of its parent; with 0 or `None`, the whole TypePath. Since the context always ends with the class of the node, two bunches with the same context are of the same class, and have the same `POOL` and `SIZE`. Used by the crossovers of `src/byron/operators/macro_bunch_xovers.py` (`macro_bunch_*`) and of `src/byron/operators/frame_xovers.py` (`swap_frame_*`), through their `_choose_pair`.

## Pseudocode

```text
T ← NodeView(G, node).typepath                              # (1)
return T[−limit_context:] if limit_context else T           # (2)
```

## Steps

1. Read the TypePath of the node, from `MacroZero` to the node itself.
2. Keep its last `limit_context` classes, or all of them when `limit_context` is 0 or `None`.
