# _subtree

Private function, defined in `src/byron/operators/crossovers.py`.

## Overview

Returns the nodes of a subtree of the structure tree, in preorder and in phenotype order. Only `FRAMEWORK` edges are followed, never the `LINK` edges of the structural parameters, so the subtree never includes the targets of its references. The root need not be linked to `NODE_ZERO`.

Used by the genetic operators `bunch_onepoint_crossover`, `subtree_crossover` and `swap_selement`, directly or through other helpers.

## Pseudocode

```text
return list(select_nodes(G, within=root, include_zero=True))  # (1)
```

## Steps

1. Visit with `select_nodes` the subtree of the root, which is included, depth-first in phenotype order, and return the nodes as a list.
