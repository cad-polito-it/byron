# _has_swappable_children

Private function, defined in `src/byron/operators/mutations.py`.

## Overview

Tells whether a node has two children that may trade places, that is, whether `_swappable_groups` returns at least one group. It takes a `NodeView`, so that it can be the `where` predicate of `select_nodes`. Used by the genetic operator `shuffle_frame`.

## Pseudocode

```text
return _swappable_groups(view.graph, view.node) ≠ []   # (1)
```

## Steps

1. Ask `_swappable_groups` for the groups of the node, and tell whether there is any.
