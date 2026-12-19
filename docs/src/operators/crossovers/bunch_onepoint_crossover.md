> This file is part of [**Byron v0.8**](https://pypi.org/project/byron/)\
> Copyright ©️ 2023-26 Giovanni Squillero and Alberto Tonda\
> SPDX-License-Identifier: [Apache-2.0](https://opensource.org/license/apache-2-0/)

# bunch_onepoint_crossover

Crossover (`num_parents=2`), defined in `src/byron/operators/crossovers.py`.

## Overview

Recombines two bunches of the same type, as a one-point crossover of two lists: the bunch of the offspring keeps the first children of a bunch of the first parent, and takes the last children of a bunch of the same type of the second parent. The two cut points are drawn uniformly among those that respect the size of the bunch and that change it, so the offspring is never one of the parents. Only the structure tree is spliced: nothing outside the two bunches is removed or copied. References inside the copied tail keep their targets; afterwards, every reference of the offspring without a legal target, e.g. a jump of the head into the old tail, gets a new one. `strength` is ignored.

## Pseudocode

`fail` raises `ByronOperatorFailure`.

```text
offspring ← clone(parent1);  G1 ← offspring.genome;  G2 ← parent2.genome      # (1)
B1, B2 ← _nodes_by_type(G1, _is_bunch), _nodes_by_type(G2, _is_bunch)         # (2)
common ← [T in B1 if T in B2]                                                 # (3)
if common = []: fail                                                          # (3)
T ← choice(common);  n1 ← choice(B1[T]);  n2 ← choice(B2[T])                  # (4)
C1, C2 ← _children(G1, n1), _children(G2, n2)                                 # (5)
cut1, cut2 ← _draw_cuts(|C1|, |C2|, T.SIZE[0], T.SIZE[1] − 1)                 # (6)
if _content(G1, C1[cut1:]) = _content(G2, C2[cut2:]): fail                    # (7)
remove the subtrees of C1[cut1:] from G1                                      # (8)
new ← _copy_subtrees(G2, C2[cut2:], G1)                                       # (9)
add a FRAMEWORK edge n1 → r for each r in new                                 # (10)
set_successors_order(n1, C1[:cut1] + new)                                     # (10)
_repair_references(G1)                                                        # (11)
return [offspring]                                                            # (12)
```

## Steps

1. Clone `parent1` into the offspring; the parents are never modified.
2. In each parent, map every bunch type (`MacroBunch` or `FrameBunch`) to the list of its nodes.
3. Keep the bunch types present in both parents, in the order of `parent1`, never in the order of a set (classes hash as strings, randomized in each process). If there are none, abort.
4. Pick a common type, then a bunch of that type in each parent.
5. List the children of both bunches, in phenotype order.
6. Draw the cut points: the offspring keeps `C1[:cut1]` and takes `C2[cut2:]`. `_draw_cuts` aborts if no cut gives a legal size.
7. If the new tail holds exactly what the old one held, abort: the offspring would equal `parent1`.
8. Remove the old tail, following `FRAMEWORK` edges only, with `remove_nodes`, so that a shared value owned by a removed macro passes to another instance.
9. Copy the new tail with `_copy_subtrees`: new nodes, in preorder, so that the tail keeps its order; references inside the tail keep their targets, the others are left unset. The packed trees of the frame parameters of the copied macros, nested ones included, are copied with them and hung from `NODE_ZERO`; before 18-Dec-2026 they got new random trees, so the crossover threw away the donor's expressions and blocks (known bug M19).
10. Attach the new children to the bunch, after the head.
11. Give a new target to every reference without a legal one, in the whole offspring; this aborts if a reference has none.
12. Return the offspring as a one-element list. The `@genetic_operator` wrapper then removes the genome components not connected to `NODE_ZERO`, drops the offspring if it is not valid, and records its lineage.
