# _children

Private function, defined in `src/byron/operators/crossovers.py`.

## Overview

Returns the children of a node in the structure tree, in the order of the phenotype. The phenotype lists the children of a node by node id (see `get_structure` and PROBLEMS.md H5), which may differ from the order of the edges.

## Pseudocode

```text
return sorted(get_successors(node))                                        # (1)
```

## Steps

1. Take the targets of the outgoing `FRAMEWORK` edges, and sort them by id.
