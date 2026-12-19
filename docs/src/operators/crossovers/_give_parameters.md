> This file is part of [**Byron v0.8**](https://pypi.org/project/byron/)\
> Copyright ©️ 2023-26 Giovanni Squillero and Alberto Tonda\
> SPDX-License-Identifier: [Apache-2.0](https://opensource.org/license/apache-2-0/)

# _give_parameters

Private function, defined in `src/byron/operators/crossovers.py`.

## Overview

Gives to a macro of `G` the parameters that `_take_parameters` took from a macro of the same type in `donor`. The old references of the macro are cut first, removing their `LINK` edges. Plain parameters are stored as they are, since they are already copies. Structural parameters are new instances, fastened to the macro: a local reference takes the sibling at the same offset, if there is one; a global reference to be copied takes the copy of its target, after the tree that holds it is copied from `donor` with `_copy_subtrees` and attached to `NODE_ZERO`, once for all the references to it. A reference whose target cannot be found is left unset, for `_repair_references`. `donor` must still hold the trees named by the links: `swap_selement` changes only the swapped macro and adds trees, so it can give in both directions.

Used by the genetic operator `swap_selement`, directly or through other helpers.

## Pseudocode

```text
for each swappable structural p of node: p.value ← None                    # (1)
copies ← {}                                                                # (2)
for each (key, gene, link) in genes:                                       # (3)
    p ← new gene() if gene is a class, else gene;  node[key] ← p           # (3)
    if p is not structural: continue                                       # (3)
    p.fasten(node)                                                         # (4)
    if link is ('offset', k):                                              # (5)
        S ← the children of the parent of node;  j ← index of node in S + k  # (5)
        if 0 ≤ j < |S|: p.value ← S[j]                                     # (5)
    elif link is ('copy', r, i):                                           # (6)
        if r not in copies:                                                # (6)
            copies[r] ← _copy_subtrees(donor, [r], G, copies=copies);  add NODE_ZERO → copies[r]  # (6)
        p.value ← _subtree(G, copies[r])[i]                                # (6)
```

## Steps

1. Cut the old references of the macro, removing their `LINK` edges.
2. Each tree of `donor` is copied at most once.
3. Store each new parameter under its key: plain ones as they are, structural ones as new instances.
4. Fasten each reference to the macro.
5. A local reference takes the sibling at the same offset, if it exists; its legality is checked later.
6. A global reference to another tree takes the copy of its target. New nodes are created in preorder, so the target has the same position in the copy as in the original. The packed trees of the frame parameters nested in the copied tree are copied too, and `copies` is shared with `_copy_subtrees`, so each tree is copied once for all the genes (known bug M19, fixed on 18-Dec-2026).
