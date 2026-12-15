# subtree_crossover

Crossover (`num_parents=2`), defined in `src/byron/operators/crossovers.py`.

## Overview

Recombines two individuals by swapping a subtree, as in genetic programming: the subtree of a frame of the first parent is replaced, in the same position among its siblings, by a copy of the subtree of a frame of the same type of the second parent. Bunches are left to `bunch_onepoint_crossover`, and the top frame is never chosen, since replacing it would just copy the second parent. Only the structure tree is spliced. References inside the copied subtree keep their targets; afterwards, every reference of the offspring without a legal target, e.g. a call to the replaced frame, gets a new one. `strength` is ignored.

## Pseudocode

`fail` raises `ByronOperatorFailure`.

```text
offspring ← clone(parent1);  G1 ← offspring.genome;  G2 ← parent2.genome        # (1)
F1, F2 ← _nodes_by_type(G1, _is_inner_frame), _nodes_by_type(G2, _is_inner_frame)  # (2)
common ← [T in F1 if T in F2]                                                   # (3)
if common = []: fail                                                            # (3)
T ← choice(common);  n1 ← choice(F1[T]);  n2 ← choice(F2[T])                    # (4)
if _content(G1, [n1]) = _content(G2, [n2]): fail                                # (5)
u ← get_predecessor(n1);  S ← _children(G1, u);  i ← index of n1 in S           # (6)
remove _subtree(G1, n1) from G1                                                 # (7)
r ← _copy_subtrees(G2, [n2], G1);  add a FRAMEWORK edge u → r                    # (8)
M ← _renumber(G1, S[i+1:])                                                      # (9)
set_successors_order(u, S[:i] + [r] + [M[s] for s in S[i+1:]])                  # (9)
_repair_references(G1)                                                          # (10)
return [offspring]                                                              # (11)
```

## Steps

1. Clone `parent1` into the offspring; the parents are never modified.
2. In each parent, map every frame type to the list of its nodes, excluding bunches and the top frame (`_is_inner_frame`). The frames that global references create under `NODE_ZERO` are eligible.
3. Keep the frame types present in both parents, in the order of `parent1`. If there are none, abort.
4. Pick a common type, then a frame of that type in each parent.
5. If the two subtrees are identical, abort: the offspring would equal `parent1`.
6. Find the parent of the chosen frame, its children in phenotype order, and the position of the frame among them.
7. Remove the subtree of the frame, following `FRAMEWORK` edges only.
8. Copy the donor subtree with `_copy_subtrees` and attach it to the same parent.
9. The phenotype lists children by node id, and the copy has the highest ids: renumber the following siblings, so that the copy takes the place of the removed subtree, and align the order of the edges.
10. Give a new target to every reference without a legal one, in the whole offspring; this aborts if a reference has none.
11. Return the offspring as a one-element list. The `@genetic_operator` wrapper then drops it if it is not valid, records its lineage, and removes the genome components not connected to `NODE_ZERO`.
