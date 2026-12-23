# _add_to_bunch

> **OUTDATED:** the code changed after this note was written. Run `/describe-function _add_to_bunch` to update it.

Private function, defined in `src/byron/framework/parameter_structural_global.py`.

## Overview

Adds a new macro of a given class to a bunch, in a random place among its children, initializes it, and returns its `NodeReference`. Used by the `mutate` of `_global_reference` to create a new target, both for a reference to a macro and for a reference to a frame that contains a growable bunch.

## Pseudocode

```text
C ← successors(bunch)                                                          # (1)
m ← unroll_selement(macro_type, G)                                             # (2)
add FRAMEWORK edge bunch → m                                                   # (2)
if C ≠ ∅:                                                                      # (3)
    i ← random_int(0, |C| + 1)
    set_successors_order(bunch, C[:i] + [m] + C[i:])
initialize_subtree(m)                                                          # (4)
return m                                                                       # (5)
```

## Steps

1. Take the current children of the bunch, in order.
2. Unroll the macro as a detached node and attach it to the bunch.
3. If the bunch had children, move the new macro to a random position among them, the last one included (until 17-Dec-2026 never last, known bug L13).
4. Initialize its parameters there, so that its local references see their true siblings; before 18-Dec-2026 it was initialized before being moved (H5).
5. Return the reference to the new node.
