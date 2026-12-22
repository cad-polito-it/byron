# _swap_frame

Private function, defined in `src/byron/operators/frame_xovers.py`.

## Overview

The swap of subtrees behind the four variants `swap_frame_exact`, `swap_frame_approx_1`, `swap_frame_approx_2` and `swap_frame_any`, which differ only in `limit_context`. It draws a node in each parent, two nodes with the same context (`_choose_pair`): a frame, a bunch, or a macro with parameters, never node zero nor the root of the body. Each offspring is a clone of one parent in which the subtree of its node is replaced, in the same position, by a copy of the subtree of the other node (`_replace_subtree`). Swapping two single macros exchanges their parameters; swapping two bunches exchanges them whole, unlike the crossovers of `src/byron/operators/macro_bunch_xovers.py`, which work inside a bunch. `strength` is ignored. It aborts if no pair of nodes is compatible, or if a reference cannot get a new target. An offspring equal to one of the parents, e.g., when the two subtrees are identical, or when the swap rebuilds the other parent, is dropped by the `@genetic_operator` wrapper, which aborts the call if none is left.

## Pseudocode

`fail` raises `ByronOperatorFailure`.

```text
(n1, n2) ← _choose_pair(G1, G2, limit_context)                          # (1)
o1 ← _root_offsets(G1, n1); o2 ← _root_offsets(G2, n2)                  # (2)
C1 ← clone(parent1); C2 ← clone(parent2)                                # (3)
_replace_subtree(C1, _clone_ids(G1, C1)[n1], G2, n2, o2)                # (4)
_replace_subtree(C2, _clone_ids(G2, C2)[n2], G1, n1, o1)                # (4)
return [C1, C2]                                                         # (5)
```

## Steps

1. Draw a pair of nodes with the same context, one in each parent; abort if there is none. In paranoia mode, first check that `limit_context` is `None` or a non-negative integer.
2. Take the offsets of the targets of the local references of each root among its siblings.
3. Clone both parents. Until 22-Dec-2026 the function first aborted when the two subtrees held the same (`_describe`); now the wrapper drops any offspring equal to a parent.
4. In each clone, map the chosen node to its new id (`_clone_ids`, since a clone renumbers its nodes in the same order), and replace its subtree with a copy of the subtree of the other parent, which keeps the offsets of the donor.
5. Return the two offspring.
