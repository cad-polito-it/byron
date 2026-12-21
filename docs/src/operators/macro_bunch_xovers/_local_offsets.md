# _local_offsets

Private function, defined in `src/byron/operators/macro_bunch_xovers.py`.

## Overview

For each child of a bunch, maps the key of each of its local references that points to a sibling to the offset of the target: its position among the children minus the position of the child, so that -1 is the previous macro, -2 the one before it, and 0 the macro itself. References without a target are left out. The offsets are read on the parents, before the crossover changes anything, and `_assemble` applies them again in the new bunch. Used by all the genetic operators of `src/byron/operators/macro_bunch_xovers.py` (`macro_bunch_*`), through `_crossover`.

## Pseudocode

```text
position[c] ← index of c, for each c in children              # (1)
return [{k: position[p.value] − i                             # (2)
         for (k, p) in the attributes of c                    # (2)
         if _is_local_reference(p) and p.value ∈ position}    # (2)
        for (i, c) in enumerate(children)]                    # (2)
```

## Steps

1. Index the children by their position.
2. For each child, record the offset of every local reference that points to one of them.
