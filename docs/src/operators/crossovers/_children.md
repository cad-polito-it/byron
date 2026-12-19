# _children

Private function, defined in `src/byron/operators/crossovers.py`.

## Overview

Returns the children of a node in the structure tree, in the order of the phenotype, which is the order of the `FRAMEWORK` edges (see `get_structure` and `set_successors_order`).

Used by the genetic operators `bunch_onepoint_crossover`, `subtree_crossover` and `swap_selement`, directly or through other helpers.

## Pseudocode

```text
return list(get_successors(node))                                          # (1)
```

## Steps

1. Take the targets of the outgoing `FRAMEWORK` edges, in the order of the edges. Before 18-Dec-2026 they were sorted by id, which was the order of the dump then (H5).
