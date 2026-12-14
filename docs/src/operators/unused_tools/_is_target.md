# _is_target

Private function, defined in `/src/byron/operators/unused_tools.py`.

## Overview

Tells whether a node is the target of at least one reference, i.e., whether it has more than one incoming edge (its `FRAMEWORK` parent plus at least one `LINK`). It is used only by `group_selements`.

## Pseudocode

```text
return in_degree(G, n) > 1  # (1)
```

## Steps

1. Return whether the node has more than one incoming edge. A root hung from `NODE_ZERO` by a global reference has the `FRAMEWORK` edge and the `LINK` edge, so it counts as a target.
