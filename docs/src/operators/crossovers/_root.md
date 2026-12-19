# _root

Private function, defined in `src/byron/operators/crossovers.py`.

## Overview

Returns the root of the tree under `NODE_ZERO` that holds a node: the top frame for the main program, or the frame that a global reference created for a procedure. Only `FRAMEWORK` edges are followed.

Used by the genetic operator `swap_selement`, directly or through other helpers.

## Pseudocode

```text
while (p ← get_predecessor(node)) ≠ NODE_ZERO:                            # (1)
    node ← p                                                               # (1)
return node                                                                # (2)
```

## Steps

1. Climb the structure tree until the parent is `NODE_ZERO`.
2. Return the last node reached.
