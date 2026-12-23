# remove_macro_from_bunch

> **OUTDATED:** the code changed after this note was written. Run `/describe-function remove_macro_from_bunch` to update it.

Mutation (`num_parents=1`), defined in `src/byron/operators/mutations.py`.

## Overview

Shrinks the individual by deleting one macro from a bunch, such as an instruction from a block of code. Only macros that no reference points to can be removed, so no reference is left dangling. `strength` biases the choice toward the macro types that are least common among the candidates.

## Pseudocode

`fail` raises `ByronOperatorFailure`.

```text
offspring ← clone(parent);  G ← offspring.genome                           # (1)
bunches ← select_nodes(G, element=MacroBunch, shrinkable=True)            # (2)
if bunches = ∅: fail                                                       # (2)
b ← choice(bunches)                                                        # (3)
candidates ← select_nodes(G, element=Macro, within=b, referenced=False)    # (4)
if candidates = ∅: fail                                                    # (5)
sort candidates by the frequency of their macro type, most common first    # (6)
eligible ← candidates[⌊len(candidates) · (1 − strength)⌋ :]                # (7) never empty if strength > 0
remove node choice(eligible) from G                                        # (8)
return [offspring]                                                         # (9)
```

## Steps

1. Clone the parent into the offspring; the parent is never modified.
2. Collect, with `select_nodes` in the order of `G.nodes`, the `MacroBunch` nodes that can still shrink, that is, whose number of children is above the minimum size `SIZE[0]`. If there are none, abort with `ByronOperatorFailure`.
3. Pick one of these bunches uniformly at random.
4. Collect with `select_nodes`, as candidates, the macros of the subtree of the bunch, in phenotype order, that are not the target of any reference. Macros are leaves of the structure tree, so they are the children of the bunch. Before 17-Dec-2026 the candidates came from a depth-first visit of the whole genome, which also followed `LINK` edges, and the other macros it reached were candidates too: from a macro with a frame parameter, the visit entered the packed tree, whose macros are not targets of references, and removed one of them, breaking the frame (e.g., the first operand of an expression). Until 21-Dec-2026 that visit still gave the order of the children, which differed from the phenotype order when a child referenced a later sibling.
5. If there are no candidates, abort with `ByronOperatorFailure`.
6. Sort the candidates by how many times their macro type occurs among the candidates, from the most common to the least common.
7. Keep only the last `strength` fraction of the sorted list, that is, the least common types: with `strength == 1` all candidates are eligible, with smaller values only the rarer ones. With any positive `strength` at least one candidate is eligible; the `@genetic_operator` wrapper rejects a `strength` of 0 in paranoia mode, which left the list empty and made `rrandom.choice` raise `ValueError` (known bug L14, fixed on 22-Dec-2026).
8. Pick one of the eligible macros uniformly at random and remove its node from the genome, together with all its edges (the `FRAMEWORK` edge from the bunch and the `LINK` edges of its own references), with `remove_nodes`, so that a shared value it owns passes to another instance (before 18-Dec-2026 it was frozen, M21).
9. Return the offspring as a one-element list.
10. The `@genetic_operator` wrapper removes any genome component not connected to `NODE_ZERO`, drops the offspring if it is not valid (for instance, if the removed macro belonged to another bunch that is now too small), and records its lineage.
