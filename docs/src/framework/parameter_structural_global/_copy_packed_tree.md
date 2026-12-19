> This file is part of [**Byron v0.8**](https://pypi.org/project/byron/)\
> Copyright ©️ 2023-26 Giovanni Squillero and Alberto Tonda\
> SPDX-License-Identifier: [Apache-2.0](https://opensource.org/license/apache-2-0/)

# _copy_packed_tree

Private function, defined in `src/byron/framework/parameter_structural_global.py`.

## Overview

Copies a packed tree inside its own graph, and returns the root of the copy, which is not linked to any node. The partial mutation of a frame parameter changes this copy, not the tree itself. The structural parameters of the copy point to the copy of their target if the target is in the tree, as a local reference does, and to the same target otherwise: a nested frame parameter shares the tree of the original, and a global reference calls the same subroutine.

## Pseudocode

```text
O ← _subtree(G, root)                                            # (1)
(r,) ← _copy_subtrees(G, [root], G, copy_packed=False)          # (2)
for (o, n) in zip(O, _subtree(G, r)):                            # (3)
    for each structural parameter P of o, under key k:           # (3)
        if n[k].value is None: n[k].value ← P.value              # (3)
return r                                                         # (4)
```

## Steps

1. List the nodes of the tree in preorder, following only `FRAMEWORK` edges: the nested packed trees, reached by `LINK` edges, are not part of it.
2. Copy the tree with `_copy_subtrees` of `src/byron/operators/crossovers.py`, from the graph into itself, with `copy_packed=False`, so that the nested trees are not copied: step 3 shares them. Elements and plain parameters are copied, shared parameters share the value of the graph, and structural parameters point to the copy of their target if it was copied, and are unset otherwise.
3. The new nodes are created in preorder, and the children of each copy are linked in the order of the original, so the two preorders match node by node. Each structural parameter left unset in the copy takes the target of the original.
4. Return the new root.
