# _crossover

Private function, defined in `src/byron/operators/macro_bunch_xovers.py`.

## Overview

Runs the steps that all the crossovers between macro bunches share. It draws a pair of compatible bunches whose sizes `accept` takes (`_choose_pair`), asks `draw` for the plans of the two new bunches, clones the parents, and gives each clone its new bunch (`_assemble`), taking the other macros from the other parent. Both `accept` and `draw` get the numbers of macros of the two bunches and their legal range of sizes (`_size`). A plan lists the macros of a new bunch as `(parent, index)`: the `index`-th child of the bunch of parent 0 or 1. Aborts if no pair is compatible, if `draw` fails, if each offspring has the same bunch as its parent, or if a reference cannot get a new target. Used by all the genetic operators of `src/byron/operators/macro_bunch_xovers.py` (`macro_bunch_*`), through the five crossovers.

## Pseudocode

`fail` raises `ByronOperatorFailure`.

```text
assert limit_context = None or limit_context ≥ 0                                          # (1)
B1, B2 ← _choose_pair(G1, G2, limit_context, accept)                                      # (2)
C1, C2 ← _children(G1, B1), _children(G2, B2)                                             # (3)
plan1, plan2 ← draw(|C1|, |C2|, _size(G1, B1))                                            # (4)
offsets ← _local_offsets(G1, C1), _local_offsets(G2, C2)                                  # (5)
offspring ← [clone(parent1), clone(parent2)]                                              # (6)
for r in (0, 1):                                                                          # (7)
    id ← _clone_ids(Gr, offspring[r].genome)                                              # (7)
    _assemble(offspring[r].genome, id[Br], id[Cr], G(1−r), C(1−r), r, plan_r, offsets)    # (8)
if every new bunch has the _content of its parent's: fail                                 # (9)
return offspring                                                                          # (10)
```

## Steps

1. Check `limit_context`, in paranoia mode only.
2. Draw the pair of bunches (`_choose_pair`); it aborts if none is compatible.
3. List the macros of both bunches, in phenotype order.
4. Ask `draw` for the two plans; the draws of `_one_cut_different` and `_two_cut` choose among legal cuts only.
5. Record, in the parents, the offset of the target of every local reference of the two bunches (`_local_offsets`), before anything changes.
6. Clone both parents; the parents are never modified.
7. Map the nodes of each parent to those of its clone (`_clone_ids`): `Individual.clone` gives new ids to the nodes.
8. Give the bunch of each clone the macros of its plan (`_assemble`), with the other parent as the donor.
9. Abort if each offspring has the same bunch as its parent, compared by `_content`: e.g., the swapped macros were identical.
10. Return the two offspring. The `@genetic_operator` wrapper of the public variant then removes the unreachable components, sorts the children by `_order`, drops the offspring that are not valid, and records their lineage.
