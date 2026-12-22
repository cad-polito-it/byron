# _copy_global_targets

Private function, defined in `src/byron/operators/xover_tools.py`.

## Overview

Copies into an offspring the trees that the global references of its copied macros need. `_copy_subtrees` sets a reference of a copy only if its target was copied too; otherwise, a global reference points, in the donor, either into the body, the tree of the top frame, which cannot be copied without a place in the offspring, or into another tree hung from node zero, such as a procedure that a global reference created. That tree is copied under node zero of the offspring, once however many references point into it, and the reference points to the node in the same preorder position of the copy. References into the body are left unset, for `_repair_references`. Used by the crossovers of `src/byron/operators/macro_bunch_xovers.py` (`macro_bunch_*`) and of `src/byron/operators/frame_xovers.py` (`swap_frame_*`), through `_assemble` and `_replace_subtree`.

## Pseudocode

```text
for (o, n) in zip(old, new):                                                         # (1)
    for (key, d) in the attributes of o in donor:                                    # (1)
        if not _is_global_reference(d) or d.value = None: continue                   # (1)
        p ← the attribute key of n in G                                              # (2)
        if p.value ≠ None: continue                                                  # (2)  copied with it
        root ← _root(donor, d.value)                                                 # (3)
        if root is the top frame: continue                                           # (3)  left to repair
        if root ∉ copies:                                                            # (4)
            copies[root] ← _copy_subtrees(donor, [root], G, copies)                  # (4)
            add a FRAMEWORK edge NODE_ZERO → copies[root]                            # (4)
        p.value ← _subtree(G, copies[root])[_subtree(donor, root).index(d.value)]    # (5)
```

## Steps

1. Visit the global references with a target of the copied macros, in the donor.
2. Skip those whose copy already has a target: the target was copied too.
3. Find the tree of the target; skip it if it is the body.
4. Copy the tree once, with its own packed trees, sharing `copies` with `_copy_subtrees`, and hang it from node zero; the copy comes after the existing trees, so it is dumped after them.
5. Point the reference to the node in the same preorder position of the copy.
