# _get_first_macro

Private function, defined in `src/byron/tools/graph.py`.

## Overview

Returns the first `MACRO` node met by a depth-first, preorder visit of the structure tree from `root`, or `None` if there is none. It reads only the `_type` of the nodes, so it works on the plain genomes that the command line rebuilds from a checkpoint. `_genome_lgp_columns` (behind `Individual._lgp_columns` and `byron export -f lgp`) uses it to redirect the references to frames drawn by `as_lgp`.

## Pseudocode

```text
return next(select_nodes(G, kind=MACRO, within=root, include_zero=True), None)  # (1)
```

## Steps

1. Visit with `select_nodes` the subtree of `root` in preorder, and return the first node whose `_type` is `MACRO`. If `root` is a macro, it is returned itself.
