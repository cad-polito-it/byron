# _matches_typepath

Function, defined in `src/byron/tools/selector.py`.

## Overview

Tells whether the ancestors of a node match a partial TypePath, as defined in "Absolute and partial TypePaths" in `docs/terminology.md`: the classes of the pattern must appear, consecutive and in the same order, among the classes of the elements of the path, the node itself excluded. The empty pattern matches every node. Since `MacroZero` is only at node zero, a pattern that starts with it, an absolute TypePath, can only match from there. Used by `select_nodes` for the filter `typepath`.

## Pseudocode

```text
m ← |pattern|                                                     # (1)
classes ← classes of the elements of path, without the last one   # (1)
return any(classes[j - m : j] = pattern for j ∈ [m, |classes|])  # (2)
```

## Steps

1. Take the classes of the elements of the path, without the node itself.
2. Look for the pattern at every position; the comparison is `==`, so a class equals its name too (`SElementMeta`).
