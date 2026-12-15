# _renumber

Private function, defined in `src/byron/operators/crossovers.py`.

## Overview

Gives new, higher ids to the nodes of some subtrees, in order, and returns the mapping. Since the phenotype lists the children of a node by id, renumbering the siblings that follow a new subtree moves them after it. The `LINK` edges follow the nodes, and the structural parameters of the renumbered nodes are fastened again, as `Node.reset_labels` does.

## Pseudocode

```text
mapping ← {n: Node() for the nodes n of the subtrees of roots, in order}   # (1)
relabel the nodes of G in place with mapping                               # (2)
fasten again the structural parameters of the renumbered nodes            # (3)
return mapping                                                             # (4)
```

## Steps

1. Give each node a new id, subtree by subtree, in preorder.
2. Relabel the nodes in place; edges keep their keys and attributes.
3. Fasten each structural parameter of a renumbered node to its new id, so that it finds its `LINK` edge again.
4. Return the mapping.
