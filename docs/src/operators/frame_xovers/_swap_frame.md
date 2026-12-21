# _swap_frame

Private function, defined in `src/byron/operators/frame_xovers.py`.

## Overview

The swap of subtrees behind the four variants `swap_frame_exact`, `swap_frame_approx_1`, `swap_frame_approx_2` and `swap_frame_any`, which differ only in `limit_context`. It draws a node in each parent, two nodes with the same context (`_choose_pair`): a frame, a bunch, or a macro with parameters, never node zero nor the root of the body. Each offspring is a clone of one parent in which the subtree of its node is replaced, in the same position, by a copy of the subtree of the other node (`_replace_subtree`). Swapping two single macros exchanges their parameters; swapping two bunches exchanges them whole, unlike the crossovers of `src/byron/operators/macro_bunch_xovers.py`, which work inside a bunch. `strength` is ignored. It aborts if no pair of nodes is compatible, if the two subtrees are identical, so that the offspring would equal the parents, or if a reference cannot get a new target.

## Pseudocode

`fail` raises `ByronOperatorFailure`.

```text
(n1, n2) ← _choose_pair(G1, G2, limit_context)                          # (1)
o1 ← _root_offsets(G1, n1); o2 ← _root_offsets(G2, n2)                  # (2)
if _describe(G1, n1, o1) = _describe(G2, n2, o2): fail                  # (3)
C1 ← clone(parent1); C2 ← clone(parent2)                                # (4)
_replace_subtree(C1, _clone_ids(G1, C1)[n1], G2, n2, o2)                # (5)
_replace_subtree(C2, _clone_ids(G2, C2)[n2], G1, n1, o1)                # (5)
return [C1, C2]                                                         # (6)
```

## Steps

1. Draw a pair of nodes with the same context, one in each parent; abort if there is none. In paranoia mode, first check that `limit_context` is `None` or a non-negative integer.
2. Take the offsets of the targets of the local references of each root among its siblings.
3. Abort if the two subtrees hold the same: the same content (`_content`), the same offsets, and the same trees reached by their global references.
4. Clone both parents.
5. In each clone, map the chosen node to its new id (`_clone_ids`, since a clone renumbers its nodes in the same order), and replace its subtree with a copy of the subtree of the other parent, which keeps the offsets of the donor.
6. Return the two offspring.
