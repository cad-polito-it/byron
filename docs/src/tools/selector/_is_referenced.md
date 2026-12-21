# _is_referenced

Function, defined in `src/byron/tools/selector.py`.

## Overview

Tells whether a node is the target of a reference, i.e., whether a `LINK` edge enters it. Used by `select_nodes` for the filter `referenced`.

## Pseudocode

```text
return any(type = LINK for (_, node, type) ∈ in_edges(node))  # (1)
```

## Steps

1. Return true if any edge that enters the node has `_type` `LINK`.
