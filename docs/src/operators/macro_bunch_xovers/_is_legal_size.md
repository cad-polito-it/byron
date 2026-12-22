# _is_legal_size

Private function, defined in `src/byron/operators/macro_bunch_xovers.py`.

## Overview

Tells whether a bunch may hold `n` macros, given the least and the greatest legal numbers, both included (`_size`). Used by all the genetic operators of `src/byron/operators/macro_bunch_xovers.py` (`macro_bunch_*`), through `_one_cuts` and `_two_cut_lengths`.

## Pseudocode

```text
return size[0] ≤ n ≤ size[1]                                # (1)
```

## Steps

1. Compare `n` with both bounds.
