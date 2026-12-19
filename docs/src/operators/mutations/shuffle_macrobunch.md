> This file is part of [**Byron v0.8**](https://pypi.org/project/byron/)\
> Copyright ©️ 2023-26 Giovanni Squillero and Alberto Tonda\
> SPDX-License-Identifier: [Apache-2.0](https://opensource.org/license/apache-2-0/)

# shuffle_macrobunch

Mutation (`num_parents=1`), defined in `src/byron/operators/mutations.py`.

## Overview

Reorders the macros of a bunch, such as the instructions of a block of code, by swapping random pairs of them. The macros themselves, their parameters and their references are left untouched: only their order changes. At least one swap is always done; `strength` is the probability of each further swap, up to `len(bunch) − 1` swaps in all. The operator fails if no `MacroBunch` holds at least two macros, or if the new order leaves a local reference outside its allowed targets, such as a backward-only jump now pointing forward.

## Pseudocode

`fail` raises `ByronOperatorFailure`.

```text
offspring ← clone(parent);  G ← offspring.genome                               # (1)
candidates ← [b ∈ G | b is a MacroBunch and len(successors(b)) ≥ 2]            # (2)
if candidates = ∅: fail                                                        # (2)
b ← choice(candidates)                                                         # (3)
original ← successors(b);  macros ← copy(original);  n ← len(macros)           # (3)
swaps ← 0                                                                      # (4)
while macros = original or (swaps < n − 1 and random_float() < strength):      # (4, 5)
    i ← random_int(0, n);  j ← random_int(0, n − 1)                            # (6)
    if j ≥ i: j ← j + 1                                                        # (6) j ≠ i
    swap macros[i] and macros[j];  swaps ← swaps + 1                           # (6)
successors(b) ← macros                                                         # (7) references unchanged
for each local reference r of the macros:                                      # (8)
    if r.value ∉ r.potential_targets: fail                                     # (8)
return [offspring]                                                             # (9)
```

## Steps

1. Clone the parent into the offspring; the parent is never modified.
2. Collect the `MacroBunch` nodes with at least two children along `FRAMEWORK` edges (`get_successors`). `FrameBunch` nodes are not considered. If there are none, abort with `ByronOperatorFailure`.
3. Pick one of these bunches uniformly at random, and record the original order of its macros.
4. Swap until the order of the macros differs from the original one. Steps 4 to 6 are implemented by `_swap_random_pairs`, which `shuffle_subsections` shares. The comparison is on the node order, not on the content: swapping two macros of the same type with equal parameter values counts as a change, even though the phenotype stays the same. The first check always succeeds, so at least one swap is done; later checks matter only when a swap undoes the previous ones and brings back the original order.
5. Once the order differs, do one more swap while fewer than `n − 1` swaps have been done and `rrandom.random_float()` is below `strength`. With `strength == 0` exactly one swap is done; with `strength == 1`, `n − 1` swaps are done, enough to reach any permutation, but the result is not a uniformly random shuffle. The cap keeps the loop finite at `strength == 1`, the value most EAs pass. The random draw is skipped when the order equals the original one or the cap has been reached, so the number of random numbers drawn depends on both.
6. Each swap exchanges two distinct positions, drawn uniformly among the ordered pairs: `i` in `[0, n)`, then `j` among the `n − 1` other positions.
7. Reorder the children of the bunch (`set_successors_order`), which puts its `FRAMEWORK` edges in the new order, the order in which the phenotype writes the children (before 18-Dec-2026 the phenotype ignored it, so the operator never changed the text, H5). Macros keep their nodes, parameters and `LINK` edges, so every reference still points to the same macro, which may now be on the other side of it.
8. Check every local reference of the macros in the bunch (`_has_broken_local_references`, also shared with `shuffle_subsections`), that is, the structural parameters with `potential_targets`: if its target is no longer among its potential targets, for instance a reference restricted to `backward` targets that now points forward, abort with `ByronOperatorFailure`. The check is needed because the validity checks of structural parameters only require a target, not an allowed one, so the wrapper would accept such an offspring. Global references are not checked: their targets depend on the frame type, not on the position.
9. Return the offspring as a one-element list.
10. The `@genetic_operator` wrapper removes any genome component not connected to `NODE_ZERO`, drops the offspring if it is not valid, and records its lineage.
