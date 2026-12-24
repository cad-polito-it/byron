# _swap_random_pairs

| 🖌️ |  |
| --- | --- |
| **Source** | [`operators/mutations.py`](https://github.com/cad-polito-it/byron/blob/alpha/src/byron/operators/mutations.py) |
| **Code time** | 13-Dec-2026 12:43:04 |
| **Commit** | [`a868002`](https://github.com/cad-polito-it/byron/commit/a868002a72af223a53d562fb2466d6349e85985c) *feat(operators): add shuffle_macrobunch and shuffle_subsections* |
| **Doc time** | 24-Dec-2026 10:08:27 |

## Overview

Swaps random pairs of items until their order changes: two distinct positions are swapped; then more pairs are swapped while the order equals the original one, or while fewer than `len(items) − 1` swaps were done and a random draw is below `strength`. The cap keeps the loop finite with strength 1, and `len(items) − 1` swaps can reach any permutation. The items (at least two, checked by an assertion) are not modified; the result is a new list. Used by [`shuffle_macrobunch`](shuffle_macrobunch.md) and [`shuffle_frame`](shuffle_frame.md).

## Pseudocode

```text
assert len(items) ≥ 2; original ← copy; items ← copy; swaps ← 0     # [1]
while items = original or (swaps < len − 1 and random < strength):   # [2]
    i ← random position; j ← random position ≠ i                     # [3]
    swap items[i] and items[j]; swaps += 1                           # [4]
return items                                                         # [5]
```

## Implementation

```python
def _swap_random_pairs(items: Sequence[int], strength: float) -> list[int]:
    # [step 1]
    assert len(items) >= 2, f"{PARANOIA_VALUE_ERROR}: Can't swap {len(items)} items: expected at least 2"
    original = list(items)
    items = list(items)
    swaps = 0
    # [step 2]
    while items == original or (swaps < len(items) - 1 and rrandom.random_float() < strength):
        # [step 3]
        # two distinct positions: j is drawn among the len - 1 others
        i = rrandom.random_int(0, len(items))
        j = rrandom.random_int(0, len(items) - 1)
        if j >= i:
            j += 1
        # [step 4]
        items[i], items[j] = items[j], items[i]
        swaps += 1
    # [step 5]
    return items
```
