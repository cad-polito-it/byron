# _choose_pair

Private function, defined in `src/byron/operators/macro_bunch_xovers.py`.

## Overview

Draws a pair of compatible macro bunches, one in each genome. Two bunches are compatible if they have the same context (`_context`), and if `accept` takes their numbers of macros and their legal range of sizes (`_size`); since the context ends with the class of the bunch, the two bunches have the same range. The bunches are listed with `select_nodes(G, element=MacroBunch)`, in preorder, and the pairs are drawn uniformly, so the draw does not depend on the order of a set. Aborts if no pair is compatible. Used by all the genetic operators of `src/byron/operators/macro_bunch_xovers.py` (`macro_bunch_*`), through `_crossover`.

## Pseudocode

`fail` raises `ByronOperatorFailure`.

```text
describe(G) ← [(b, _context(G, b), |_children(G, b)|)              # (1)
               for b in select_nodes(G, element=MacroBunch)]       # (1)
pairs ← [(b1, b2) for (b1, c1, n1) in describe(G1)                 # (2)
                  for (b2, c2, n2) in describe(G2)                 # (2)
                  if c1 = c2 and accept(n1, n2, _size(G1, b1))]    # (2)
if pairs = ∅: fail                                                 # (3)
return choice(pairs)                                               # (4)
```

## Steps

1. List the macro bunches of each genome, in preorder, with their context and their number of macros. Frame bunches are never listed.
2. Pair the bunches with the same context whose sizes `accept` takes.
3. Abort if no pair is left.
4. Draw a pair uniformly.
