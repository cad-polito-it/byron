# _host_nodes

Private function, defined in `src/byron/framework/parameter_structural_global.py`.

## Overview

Lists the nodes of an individual that can take one more macro of a given class: the macro bunches reachable from `NODE_ZERO` whose pool contains the macro and that are below their maximum size; with `enclosing`, the instance of the frame that bounds the scope of the reference (since 20-Dec-2026), only those inside it. A global reference to a macro creates its new targets only there. Used by the `mutate` of `_global_reference`, and so by every operator that initializes or mutates a global reference.

## Pseudocode

```text
within ← enclosing if enclosing ≠ None else NODE_ZERO                               # (1)
return select_nodes(G, element=MacroBunch, growable=True, within=within,           # (2, 3)
                    where=macro ∈ POOL, order='id')                                 # (2, 4)
```

## Steps

1. Without a scope, the visit starts from `NODE_ZERO`, so that only the nodes reachable from it are hosts: nodes of components about to be removed are not. With a scope, it is limited to the nodes whose path holds the enclosing instance, compared by identity.
2. Keep the macro bunches whose pool contains the macro (`where`).
3. Keep those with room for one more child (`growable`): the sizes of a bunch are a half-open range, `[SIZE[0], SIZE[1])`, and the children are counted along the `FRAMEWORK` edges.
4. Return the hosts sorted by node id, so that the later draw among them does not depend on the order of a set; an empty list makes the creation of the target fail.
