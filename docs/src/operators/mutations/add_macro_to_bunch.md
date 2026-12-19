> This file is part of [**Byron v0.8**](https://pypi.org/project/byron/)\
> Copyright ©️ 2023-26 Giovanni Squillero and Alberto Tonda\
> SPDX-License-Identifier: [Apache-2.0](https://opensource.org/license/apache-2-0/)

# add_macro_to_bunch

Mutation (`num_parents=1`), defined in `src/byron/operators/mutations.py`.

## Overview

Grows the individual by inserting one new, randomly initialized macro into a bunch of macros, such as a new instruction in a block of code. It changes the structure of the genome, not just parameter values. The bunch keeps respecting its maximum size, and `strength` is ignored.

## Pseudocode

`fail` raises `ByronOperatorFailure`.

```text
offspring ← clone(parent);  G ← offspring.genome                            # (1)
candidates ← [b ∈ G | b is a MacroBunch and out_degree(b) < b.SIZE[1] − 1]  # (2)
if candidates = ∅: fail                                                     # (2)
b ← choice(candidates)                                                      # (3)
children ← successors(b)                                                    # (3)
m ← unroll(choice(b.POOL), G)                                               # (4, 5) detached MACRO node
add FRAMEWORK edge b → m                                                    # (6)
if children ≠ ∅:                                                            # (7)
    i ← random_int(0, len(children) + 1)                                    # (7) i ∈ [0, len]
    successors(b) ← children[:i] + [m] + children[i:]                       # (7)
initialize(m)                                                               # (8) mutate(1) on every parameter
return [offspring]                                                          # (9)
```

## Steps

1. Clone the parent into the offspring; the parent is never modified.
2. Collect the `MacroBunch` nodes that can still grow, that is, whose number of children is below the largest allowed size, `SIZE[1] - 1` (`SIZE` is a half-open range). If there are none, abort with `ByronOperatorFailure`.
3. Pick one of these bunches uniformly at random, and record the current ordered list of its children.
4. Draw the type of the new macro uniformly at random from the bunch's `POOL`, the macro types that the bunch may contain.
5. Unroll that macro type into a new, detached node of the genome (`unroll_selement`): a `MACRO` node with one fresh, uninitialized instance of each of its parameter types, whose structural parameters are fastened to it.
6. Link the new macro to the bunch with a `FRAMEWORK` edge, which makes it the last child of the bunch.
7. If the bunch already had children, draw an index `i` in `[0, len(children)]` and reorder the children of the bunch so that the new macro sits at position `i`, before the old child that was there, or last if `i = len(children)` (before 17-Dec-2026 the range excluded the last position, known bug L13); if the bunch was empty, it simply stays as the only child. The phenotype follows this order; before 18-Dec-2026 it listed the children by node id, so the new macro was always written last (H5).
8. Give every parameter of the new macro a random initial value by calling `mutate(1)` on it; references choose their targets now, so they can point to the existing nodes of the individual. Since the macro is already in its place, a local reference sees its true siblings. Before 18-Dec-2026 the macro was initialized while it was still the last child, so a forward-only local reference never had a target, and the operator aborted.
9. Return the offspring as a one-element list.
10. The `@genetic_operator` wrapper removes any genome component not connected to `NODE_ZERO`, drops the offspring if it is not valid, and records its lineage.
