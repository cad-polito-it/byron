# reorder

Function, defined in `src/byron/tools/graph.py`.

## Overview

Sorts the children of every node of the structure tree of a genome by the extra parameter `_order` of their own element, in place. `_order` is declared in the grammar: `byron.f.macro('nop', _order=1)` for a macro, `byron.f.sequence([...], _order=1)` for a frame. Unlike the extra parameters of the dump, it is read only on the element of the child: the values of the ancestors and the defaults of `DEFAULT_EXTRA_PARAMETERS` are ignored. The sort is stable: children, with an _order come first, in increasing order of _order value; children without one come after; ties, and the children without an _order, keep their current order. _order values are not checked: values that cannot be compared, such as `'A'` and `(2, 3)`, make `sorted` raise `TypeError`.

Neither the order of the children of a `FrameSequence` nor the direction of local references is checked (see `docs/data.md`), so _order values on those elements can give individuals that the grammar would not generate.

Used by the wrapper of every genetic operator (`genetic_operator` in `src/byron/registry.py`), on every offspring, after the pruning and before the validity check.

## Pseudocode

```text
S ← [NODE_ZERO]                                                                # (1)
while S is not empty:                                                          # (2)
    n ← pop(S)
    C ← get_successors(n)                                                      # (3)
    if |C| > 1:
        P ← {c: _order of the element of c, or None | c ∈ C}                # (4)
        F ← stable_sort([c ∈ C | P[c] ≠ None], key = P)                         # (5)
        L ← [c ∈ C | P[c] = None]                                              # (5)
        if F + L ≠ C: set_successors_order(n, F + L)                           # (6)
    push C on S                                                                # (7)
```

## Steps

1. Start from node zero, with an explicit stack instead of recursion, so deep trees do not hit the recursion limit.
2. Visit the nodes one at a time; the order of the visit does not matter, since each node sorts only its own children.
3. Take the children of the node along the `FRAMEWORK` edges, in their current order.
4. Read the `_order` of each child from the `EXTRA_PARAMETERS` of its own element; a missing one is `None`.
5. Sort the children with by _order (`sorted` is stable, so ties keep their order), and keep the others in their current order. Splitting the two groups keeps `None` out of the comparisons.
6. Reorder the edges with `set_successors_order`, which keeps the `LINK` edges and their keys, only if the order changed.
7. Visit the children.
