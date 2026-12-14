# subtree_crossover

Crossover (`num_parents=2`), defined in `/src/byron/operators/crossovers.py`.

## Overview

Recombines two individuals by swapping a whole subtree, as in genetic programming: a frame of the first parent is replaced by a copy of a frame of the same type taken from the second parent. Bunches and `NODE_ZERO` are excluded, since bunches are handled by `bunch_onepoint_crossover`. `strength` is ignored.

## Pseudocode

`fail` raises `ByronOperatorFailure`.

```text
offspring ← clone(parent1);  G1 ← offspring.genome;  G2 ← parent2.genome       # (1)
F1, F2 ← frame nodes of G1, G2, except NODE_ZERO and bunches, grouped by type  # (2)
common ← keys(F1) ∩ keys(F2)                                                   # (3)
if common = ∅: fail                                                            # (3)
T ← choice(common)                                                             # (4)
n1 ← choice(F1[T]);  n2 ← choice(F2[T])                                        # (4)
u ← source of the FRAMEWORK edge entering n1                                   # (5)
if u is undefined: fail                                                        # (5)
remove dfs_preorder(G1, n1) from G1                                            # (6) follows LINK edges (C1)
copy dfs_preorder(G2, n2) into G1 with new node ids                            # (7) follows LINK edges (C1)
add FRAMEWORK edge u → copy(n2)                                                # (8) becomes the last child of u
fasten the structural parameters in subtree(copy(n2))                          # (9)
if offspring is not valid: fail                                                # (10)
return [offspring]                                                             # (11)
```

## Steps

1. Clone `parent1` into the offspring; the parents are never modified.
2. In each parent, map every frame type to the list of its nodes, excluding `NODE_ZERO` and bunches (`MacroBunch`, `FrameBunch`). Sequences and alternatives, including the top frame itself, are eligible.
3. Compute the frame types present in both parents. If there are none, abort with `ByronOperatorFailure`.
4. Pick one common frame type at random, then one node of that type in the offspring (the subtree to replace) and one in `parent2` (the subtree to graft).
5. Find the parent of the node to replace along its incoming `FRAMEWORK` edge. If there is none, abort with `ByronOperatorFailure`.
6. Remove from the offspring the node to replace, together with all the nodes reached depth-first from it. The visit runs on the whole genome, so it also follows `LINK` edges and may delete nodes outside the subtree (known bug C1).
7. Copy the donor node, together with all the nodes reached depth-first from it in `parent2` (again following `LINK` edges, known bug C1): every copied node gets a new `Node` id, deep copies of its parameters and other attributes, and a fresh instance of its selement class. The edges between copied nodes are copied with their attributes, but not their keys.
8. Link the root of the copy to the parent found in step 5 with a `FRAMEWORK` edge. The edge is added after the existing ones, so the graft becomes the last child of that parent: the position of the replaced subtree among its siblings is not restored.
9. Fasten every structural parameter in the grafted subtree, so that each reference is bound to the node that now owns it.
10. If the offspring is not valid, abort with `ByronOperatorFailure`.
11. Return the offspring as a one-element list.
12. The `@genetic_operator` wrapper records the lineage of the offspring and removes any genome component not connected to `NODE_ZERO`.
