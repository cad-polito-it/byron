# _host_nodes

Private function, defined in `src/byron/framework/parameter_structural_global.py`.

## Overview

Lists the nodes of an individual that can take one more macro of a given class: the macro bunches reachable from `NODE_ZERO` whose pool contains the macro and that are below their maximum size; with `enclosing`, the instance of the frame that bounds the scope of the reference (since 20-Dec-2026), only those inside it. A global reference to a macro creates its new targets only there. Used by the `mutate` of `_global_reference`, and so by every operator that initializes or mutates a global reference.

## Pseudocode

```text
H ← []
for n in sorted(descendants of NODE_ZERO in the structure tree Tr):           # (1)
    if enclosing ≠ None and enclosing ∉ path(n): skip n                     # (1)
    e ← element of n
    if e is a MacroBunch and macro ∈ e.POOL:                                   # (2)
        if |successors(n)| + 1 < e.SIZE[1]: append n to H                      # (3)
return H                                                                       # (4)
```

## Steps

1. Visit the nodes reachable from `NODE_ZERO` in the structure tree, in sorted order, so that the later draw among the hosts does not depend on the order of a set. Nodes of components about to be removed are not hosts. With a scope, skip the nodes whose `_path` does not contain the enclosing instance, compared by identity; the tags must be up to date, as `get_potential_targets` leaves them.
2. Keep the macro bunches whose pool contains the macro.
3. Keep those with room for one more child: the sizes of a bunch are a half-open range, `[SIZE[0], SIZE[1])`, and the children are counted along the `FRAMEWORK` edges.
4. Return the hosts; an empty list makes the creation of the target fail.
