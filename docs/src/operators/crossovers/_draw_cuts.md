> This file is part of [**Byron v0.8**](https://pypi.org/project/byron/)\
> Copyright ©️ 2023-26 Giovanni Squillero and Alberto Tonda\
> SPDX-License-Identifier: [Apache-2.0](https://opensource.org/license/apache-2-0/)

# _draw_cuts

Private function, defined in `src/byron/operators/crossovers.py`.

## Overview

Draws the cut points of a one-point crossover of two lists of lengths `length1` and `length2`: the result keeps the first `cut1` items of the first list, and the items of the second from `cut2` on. The pairs are drawn uniformly among those that give a length between `size_min` and `size_max`, both included, except the two that would give back a parent: the whole first list (`cut1 = length1`, `cut2 = length2`), or the whole second one (`cut1 = 0`, `cut2 = 0`). Either cut may fall at an end, so the head of the second list and the tail of the first can be inherited.

Used by the genetic operator `bunch_onepoint_crossover`, directly or through other helpers.

## Pseudocode

```text
choices ← []                                                               # (1)
for cut1 in 0 … length1:                                                   # (2)
    first ← max(0, length2 + cut1 − size_max, 1 if cut1 = 0)              # (2)
    last ← min(length2, length2 + cut1 − size_min, length2 − 1 if cut1 = length1)  # (2)
    if first ≤ last: append (cut1, first, last − first + 1) to choices    # (2)
total ← sum of the counts;  if total = 0: fail                             # (3)
k ← random_int(0, total)                                                   # (4)
return the k-th pair, counting through choices                             # (4)
```

## Steps

1. Collect, for each first cut, the range of legal second cuts.
2. The length of the result, `cut1 + length2 − cut2`, must be within the bounds, and the two pairs that give a parent are excluded.
3. If no pair is legal, abort with `ByronOperatorFailure`.
4. Draw one of the legal pairs uniformly, with a single random number.
