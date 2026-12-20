# _get_first_macro

Private function, defined in `src/byron/tools/graph.py`.

## Overview

Returns the first `MACRO` node met by a depth-first, preorder visit of a tree from `root`, or `None` if there is none. The docstring calls it "quick n' dirty". `_genome_lgp_columns` (behind `Individual._lgp_columns` and `byron export -f lgp`) uses it to redirect the references to frames drawn by `as_lgp`.

## Pseudocode

```text
return first n in dfs_preorder(T, root) with G.nodes[n]._type = MACRO, else None  # (1)
```

## Steps

1. Visit `T` (normally the structure tree of `G`) depth-first from `root`, and return the first node that is a macro in `G`. If `root` is a macro, it is returned itself.
