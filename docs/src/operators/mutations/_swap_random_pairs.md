# _swap_random_pairs

Private function, defined in `src/byron/operators/mutations.py`.

## Overview

Returns a permutation of a list, obtained by swapping random pairs of items until the order differs from the original one; `strength` controls how many extra swaps are done. It is the shuffling engine of `shuffle_macrobunch` and `shuffle_frame`. The input is not modified.

Used by the genetic operators `shuffle_macrobunch` and `shuffle_frame`, directly or through other helpers.

## Pseudocode

```text
assert len(items) ≥ 2                                                            # (1)
original ← list(items);  items ← list(items);  swaps ← 0                         # (2)
while items = original or (swaps < len(items) − 1 and random_float() < strength): # (3)
    i ← random_int(0, len(items))                                                # (4)
    j ← random_int(0, len(items) − 1);  if j ≥ i: j ← j + 1                      # (4)
    swap items[i], items[j];  swaps ← swaps + 1                                  # (5)
return items                                                                     # (6)
```

## Steps

1. In paranoia mode, check that there are at least two items.
2. Copy the items twice: one copy keeps the original order, the other is shuffled.
3. Keep swapping while the order equals the original one, or while fewer than `len(items) - 1` swaps were done and a random draw is below `strength`. The first swap always happens; the lower `strength`, the fewer swaps beyond those needed to change the order. The `@genetic_operator` wrapper rejects a `strength` of 0. The cap keeps the loop finite with `strength` 1, and `len(items) - 1` swaps are enough to reach any permutation. With duplicate items the order may never change, and the loop does not end.
4. Draw two distinct positions: `i` uniformly, `j` among the other `len(items) - 1` positions.
5. Swap the two items and count the swap.
6. Return the new order.
