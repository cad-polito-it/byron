# bunch_onepoint_crossover

Crossover (`num_parents=2`), defined in `/src/byron/operators/crossovers.py`.

## Overview

Recombines two individuals with a classic one-point crossover applied to a bunch, the list of children of a `MacroBunch` or `FrameBunch` node of the same type in both parents. The offspring keeps the head of the bunch of the first parent and takes the tail of the bunch of the second parent, with independent cut points. `strength` is ignored.

## Pseudocode

`fail` raises `ByronOperatorFailure`.

```text
offspring ← clone(parent1);  G1 ← offspring.genome;  G2 ← parent2.genome    # (1)
B1, B2 ← bunch nodes (MacroBunch or FrameBunch) of G1, G2, grouped by type  # (2)
common ← keys(B1) ∩ keys(B2)                                                # (3)
if common = ∅: fail                                                         # (3)
T ← choice(common)                                                          # (4)
b1 ← choice(B1[T]);  b2 ← choice(B2[T])                                     # (4)
c1 ← successors(b1);  c2 ← successors(b2)                                   # (5)
if len(c1) < 2 or len(c2) < 2: fail                                         # (5)
p1 ← random_int(1, len(c1));  p2 ← random_int(1, len(c2))                   # (6)
size ← p1 + len(c2) − p2                                                    # (7)
if size < T.SIZE[0] or size > T.SIZE[1] − 1: fail                           # (7)
for c in c1[p1:]:                                                           # (8)
    remove dfs_preorder(G1, c) from G1                                      # (8) follows LINK edges (C1)
for c in c2[p2:]:                                                           # (9, 10)
    copy dfs_preorder(G2, c) into G1 with new node ids                      # (9) follows LINK edges (C1)
    add FRAMEWORK edge b1 → copy(c)                                         # (10)
successors(b1) ← c1[:p1] + [copy(c) for c in c2[p2:]]                       # (11)
fasten the structural parameters in subtree(b1)                             # (12)
return [offspring]                                                          # (13)
```

## Steps

1. Clone `parent1` into the offspring; the parents are never modified.
2. In each parent, map every bunch type (`MacroBunch` or `FrameBunch`) to the list of its nodes.
3. Compute the bunch types present in both parents. If there are none, abort with `ByronOperatorFailure`.
4. Pick one common bunch type at random, then one node of that type in the offspring (the receiving bunch) and one in `parent2` (the donor bunch).
5. Read the ordered children of both bunches. If either has fewer than 2 children, abort with `ByronOperatorFailure`.
6. Draw the cut points: `point1` in `[1, len(children1))` and `point2` in `[1, len(children2))`. The offspring keeps `children1[:point1]`, so at least its first child and never its last, and receives `children2[point2:]`, so never the donor's first child and always its last.
7. Compute the size of the new bunch, `point1 + len(children2) - point2`. If it is below `SIZE[0]` or above `SIZE[1] - 1`, abort with `ByronOperatorFailure`.
8. Remove from the offspring the children after the cut point, each together with all the nodes reached depth-first from it. The visit runs on the whole genome, so it also follows `LINK` edges and may delete nodes outside the bunch (known bug C1).
9. Copy each donor child after the cut point, together with all the nodes reached depth-first from it in `parent2` (again following `LINK` edges, known bug C1): every copied node gets a new `Node` id, deep copies of its parameters and other attributes, and a fresh instance of its selement class. The edges between copied nodes are copied with their attributes, but not their keys.
10. Link the root of each copied child to the receiving bunch with a `FRAMEWORK` edge.
11. Reorder the children of the receiving bunch as the kept head followed by the copied tail, in the donor's order.
12. Fasten again every structural parameter in the subtree of the receiving bunch, so that each reference is bound to the node that now owns it.
13. Return the offspring as a one-element list.
14. The `@genetic_operator` wrapper drops the offspring if it is not valid, records its lineage, and removes any genome component not connected to `NODE_ZERO`.
