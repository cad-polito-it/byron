# _describe

Private function, defined in `src/byron/operators/frame_xovers.py`.

## Overview

Describes what a subtree holds, to tell whether a swap would change anything. `_content` describes every reference that leaves the subtree as external, so two subtrees that call different procedures would look identical; here, the local references of the root are also described by their offsets (`_root_offsets`), and the global references that a swap copies along, those whose target lies in a tree other than the body, by the content of that tree and the preorder position of their target in it. References into the body stay external: a swap does not copy their targets. Used by the genetic operators `swap_frame_*`, through `_swap_frame`.

## Pseudocode

```text
targets ← []                                                            # (1)
for n in _subtree(G, node):                                             # (1)
    for (k, p) in sorted attributes of n:                               # (1)
        if _is_global_reference(p) and p.value ≠ None:                  # (1)
            r ← _root(G, p.value)                                       # (2)
            if r is not the body:                                       # (2)
                targets.append((k, _content(G, [r]),                    # (2)
                                index of p.value in _subtree(G, r)))    # (2)
return (_content(G, [node]), sorted(offsets), targets)                  # (3)
```

## Steps

1. Scan the global references of the subtree that have a target, in preorder and by key.
2. For each one whose target lies in a tree hung from node zero other than the body, such as a procedure, record the key, the content of that tree, and the position of the target in it.
3. Return the content of the subtree, the sorted offsets of its root, and the targets.
