# bunch_onepoint_crossover

Crossover (`num_parents=2`), defined in `src/byron/operators/crossovers.py`.

## Overview

Recombines two individuals with a classic one-point crossover applied to a bunch, the list of children of a `MacroBunch` or `FrameBunch` node of the same type in both parents. The offspring keeps the head of the bunch of the first parent and takes the tail of the bunch of the second parent, with independent cut points. `strength` is ignored.

## Algorithm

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
