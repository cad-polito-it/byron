# _assemble

Private function, defined in `src/byron/operators/macro_bunch_xovers.py`.

## Overview

Gives the bunch of an offspring the macros of a plan. The genome `G` is a clone of the receiver, one of the parents; the other parent is the donor. The macros of the plan taken from the receiver are kept, its other macros are removed, and those taken from the donor are copied, with the packed trees of their frame parameters (`_copy_subtrees`) and the trees that their global references need (`_copy_global_targets`). Then every local reference of the new bunch, of a kept macro as well as of a copied one, gets the macro at the same offset it had in its old bunch, if the new bunch has a macro there, and every reference of the offspring without a legal target gets a new one (`_repair_references`). Aborts if a reference cannot get a new target. Used by all the genetic operators of `src/byron/operators/macro_bunch_xovers.py` (`macro_bunch_*`), through `_crossover`.

## Pseudocode

`fail` raises `ByronOperatorFailure`; `own` are the children of the bunch in `G`, before the change.

```text
taken ← [i for (p, i) in plan if p ≠ receiver]                           # (1)
old ← [donor_children[i] for i in taken];  copies ← {}                   # (1)
new ← _copy_subtrees(donor, old, G, copies)                              # (2)
_copy_global_targets(donor, old, G, new, copies)                         # (3)
kept ← {own[i] for (p, i) in plan if p = receiver}                       # (4)
remove the subtrees of the children in own \ kept                        # (4)
add a FRAMEWORK edge bunch → n for each n in new                         # (5)
new_children ← [own[i] if p = receiver else copy of donor_children[i]    # (5)
                for (p, i) in plan]                                      # (5)
set_successors_order(bunch, new_children)                                # (5)
for (position, (p, i)) in enumerate(plan):                               # (6)
    for (key, offset) in offsets[p][i]:                                  # (6)
        t ← position + offset                                            # (6)
        reference key of new_children[position] ← new_children[t]        # (6)
                                     if 0 ≤ t < |plan| else None         # (6)
_repair_references(G)                                                    # (7)  may fail
```

## Steps

1. List the macros the plan takes from the donor.
2. Copy them into `G`, in one call, so that they share the copies of the packed trees of their frame parameters: frame parameters that share a tree in the donor share its copy. A reference between two copied macros points to the copy of its target.
3. Copy the trees, such as procedures, that the global references of the copies point to in the donor (`_copy_global_targets`).
4. Remove the macros of the receiver that the plan does not keep, with `remove_nodes`, so that a shared value owned by a removed macro passes to another instance. References from the rest of the offspring to them lose their targets.
5. Attach the copies to the bunch, and put all the macros in the order of the plan, which is the order of the phenotype.
6. Apply the offsets of the local references again (the spec's "previous-previous macro"): each macro of the new bunch, whether kept or copied, points to the macro at the offset it had in its old bunch, or to nothing when that position is outside the new bunch. The sign of an offset does not change, so a backward-only reference stays backward.
7. Give a new target to every reference of the offspring without a legal one: the local references left unset, the global references into the body of the donor, and the references from elsewhere to removed macros. A global reference may create a new procedure; a local reference without any legal target aborts the crossover.
