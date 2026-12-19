> This file is part of [**Byron v0.8**](https://pypi.org/project/byron/)\
> Copyright ©️ 2023-26 Giovanni Squillero and Alberto Tonda\
> SPDX-License-Identifier: [Apache-2.0](https://opensource.org/license/apache-2-0/)

# subtree_crossover

Crossover (`num_parents=2`), defined in `src/byron/operators/crossovers.py`.

## Overview

Recombines two individuals by swapping a subtree, as in genetic programming: the subtree of a frame of the first parent is replaced, in the same position among its siblings, by a copy of the subtree of a frame of the same type of the second parent. Bunches are left to `bunch_onepoint_crossover`, and the top frame is never chosen, since replacing it would just copy the second parent. Only the structure tree is spliced. References inside the copied subtree keep their targets, and the references to the replaced frame itself, such as the frame parameters of a packed tree, point to the copy; afterwards, every reference of the offspring without a legal target, e.g. a call to a macro of the replaced frame, gets a new one. `strength` is ignored.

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
R ← [(v, k) | LINK edge v → n1 with key k in G1]                                # (7)
remove _subtree(G1, n1) from G1                                                 # (8)
r ← _copy_subtrees(G2, [n2], G1);  add a FRAMEWORK edge u → r                    # (9)
for (v, k) in R: if v ∈ G1: the parameter of v with key k ← r                   # (10)
set_successors_order(u, S[:i] + [r] + S[i+1:])                                  # (11)
_repair_references(G1)                                                          # (12)
return [offspring]                                                              # (13)
```

## Steps

1. Clone `parent1` into the offspring; the parents are never modified.
2. In each parent, map every frame type to the list of its nodes, excluding bunches and the top frame (`_is_inner_frame`). The frames that global references and frame parameters create under `NODE_ZERO` are eligible.
3. Keep the frame types present in both parents, in the order of `parent1`. If there are none, abort.
4. Pick a common type, then a frame of that type in each parent.
5. If the two subtrees are identical, abort: the offspring would equal `parent1`.
6. Find the parent of the chosen frame, its children in phenotype order, and the position of the frame among them.
7. Record the references to the chosen frame itself, as the node and the key of their `LINK` edges.
8. Remove the subtree of the frame, following `FRAMEWORK` edges only, with `remove_nodes`, so that a shared value owned by a removed macro passes to another instance.
9. Copy the donor subtree with `_copy_subtrees` and attach it to the same parent. The packed trees of the frame parameters of the copied macros, nested ones included, are copied with them and hung from `NODE_ZERO`; before 18-Dec-2026 they got new random trees, so the crossover threw away the donor's expressions and blocks (known bug M19).
10. Point the recorded references to the root of the copy, unless their node was in the removed subtree. When the frame is the root of a packed tree, its frame parameters thus write the donor's tree, which they all share as before. Before 17-Dec-2026 they lost their target and got a new random tree in step 12, so the crossover threw the donor's tree away.
11. Move the copy, the last child of the parent, to the place of the removed subtree. The phenotype follows the order of the edges, so nothing else is needed; before 18-Dec-2026 it followed the node ids, and the following siblings were renumbered (`_renumber`) to come after the copy.
12. Give a new target to every reference without a legal one, in the whole offspring; this aborts if a reference has none.
13. Return the offspring as a one-element list. The `@genetic_operator` wrapper then removes the genome components not connected to `NODE_ZERO`, drops the offspring if it is not valid, and records its lineage.
