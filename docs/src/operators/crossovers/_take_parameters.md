> This file is part of [**Byron v0.8**](https://pypi.org/project/byron/)\
> Copyright ©️ 2023-26 Giovanni Squillero and Alberto Tonda\
> SPDX-License-Identifier: [Apache-2.0](https://opensource.org/license/apache-2-0/)

# _take_parameters

Private function, defined in `src/byron/operators/crossovers.py`.

## Overview

Takes the swappable parameters of a macro (`_is_swappable`), ready to be given to another macro by `_give_parameters`. Each item is `(key, gene, link)`. A plain parameter is deep-copied, and has an empty link. A structural parameter is given by its class, and its link tells how to find its new target: `('offset', k)` for a local reference whose target is `k` siblings after the macro (negative before, 0 for itself); `('copy', root, i)` for a global reference whose target is the `i`-th node, in preorder, of a tree under `NODE_ZERO` other than the tree of the macro and the tree of the top frame; an empty link when the reference is unset, or its target lies in one of those two trees, and it will get a new target. Everything is read before any change, so that the two macros of a swap can be taken first and given afterwards.

Used by the genetic operator `swap_selement`, directly or through other helpers.

## Pseudocode

```text
genes ← []                                                                 # (1)
for each swappable (key, p) of node:                                       # (1)
    if p is not structural: append (key, deepcopy(p), ()); continue        # (2)
    link ← ();  t ← p.value                                                # (3)
    if t is set and p is a local reference:                                # (4)
        S ← the children of the parent of node                            # (4)
        if t in S: link ← ('offset', index of t in S − index of node in S)  # (4)
    elif t is set:                                                         # (5)
        r ← _root(G, t)                                                    # (5)
        if r ≠ _root(G, node) and r is not the top frame:                  # (5)
            link ← ('copy', r, index of t in _subtree(G, r))               # (5)
    append (key, type of p, link)                                          # (6)
return genes                                                               # (7)
```

## Steps

1. Visit the swappable parameters of the macro.
2. Copy each plain parameter, with no link.
3. For a structural parameter, read its target.
4. A local reference is described by the offset of its target among the siblings of the macro.
5. A global reference to a node of another tree, e.g. a called procedure, is described by the root of that tree and the position of the target in it, so that the tree can be copied. A target in the tree of the macro, or in the tree of the top frame, cannot be carried over, and gets no link.
6. Record the class of the reference, and its link.
7. Return the list.
