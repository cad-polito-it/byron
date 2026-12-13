# remove_macro_from_bunch

Mutation (`num_parents=1`), defined in `src/byron/operators/mutations.py`.

## Overview

Shrinks the individual by deleting one macro from a bunch, such as an instruction from a block of code. Only macros that no reference points to can be removed, so no reference is left dangling. `strength` biases the choice toward the macro types that are least common among the candidates.

## Algorithm

1. Clone the parent into the offspring; the parent is never modified.
2. Collect the `MacroBunch` nodes that can still shrink, that is, whose number of children is above the minimum size `SIZE[0]`. If there are none, abort with `ByronOperatorFailure`.
3. Pick one of these bunches uniformly at random.
4. Visit the genome depth-first from the bunch and collect, as candidates, the macros whose only incoming edge is the one from their parent (`in_degree == 1`), that is, the macros that are not the target of any reference. The visit runs on the whole genome, so it also follows `LINK` edges and may reach macros outside the bunch.
5. If there are no candidates, abort with `ByronOperatorFailure`.
6. Sort the candidates by how many times their macro type occurs among the candidates, from the most common to the least common.
7. Keep only the last `strength` fraction of the sorted list, that is, the least common types: with `strength == 1` all candidates are eligible, with smaller values only the rarer ones. With `strength == 0` the list is empty and `rrandom.choice` raises `ValueError` (known bug L14).
8. Pick one of the eligible macros uniformly at random and remove its node from the genome, together with all its edges (the `FRAMEWORK` edge from the bunch and the `LINK` edges of its own references).
9. Return the offspring as a one-element list.
10. The `@genetic_operator` wrapper drops the offspring if it is not valid (for instance, if the removed macro belonged to another bunch that is now too small), records its lineage, and removes any genome component not connected to `NODE_ZERO`.
