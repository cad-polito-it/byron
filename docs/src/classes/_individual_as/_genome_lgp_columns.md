# _genome_lgp_columns

Private function, defined in `src/byron/classes/_individual_as.py`.

## Overview

Returns what `lgp_figure` draws for a genome, without drawing it: the columns of macros, one for each tree hung from `NODE_ZERO`, and the references between macros. A reference to a frame becomes a reference to the first macro of the frame, found with `_get_first_macro`. It needs no Matplotlib, and only the `_type` of the nodes and the edges. Split from `_lgp_columns` on 20-Dec-2026.

## Pseudocode

```text
T ← get_structure(G)                                                                 # (1)
columns ← [select_nodes(G, kind=MACRO, within=h) for each child h of NODE_ZERO]       # (2)
drop the empty columns                                                               # (2)
links ← [(u, _get_first_macro(v, G)) for each LINK edge (u, v) of G]                 # (3)
remove the repetitions, keeping the order                                            # (3)
return columns, [(u, v) in links with v ≠ None and u ≠ v]                            # (4)
```

## Steps

1. Take the structure tree, made of the `FRAMEWORK` edges only.
2. For each child of `NODE_ZERO`, in the order of the children, list with `select_nodes` the macros of its subtree (`kind=MACRO`, which reads only the `_type` of the nodes) in depth-first preorder, the order of the phenotype; in the canonic representation their ids are increasing. The trees of frame parameters hang from `NODE_ZERO` too, so they get a column. A tree without macros gives no column.
3. Map the target of each `LINK` edge, in graph order, to the first macro of its subtree: a macro is its own first macro, a frame is replaced by its first macro, or by `None` if it holds none. Repeated pairs, such as two parameters of a macro that reference the same node, are kept once.
4. Drop the references to frames without macros and those that would point to their own source, as `forest_figure` does, and return the columns and the references.
