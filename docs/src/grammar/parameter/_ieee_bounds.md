# _ieee_bounds

| 🖌️ |  |
| --- | --- |
| **Source** | [`grammar/parameter.py`](https://github.com/cad-polito-it/byron/blob/alpha/src/byron/grammar/parameter.py) |
| **Code time** | — |
| **Commit** | — *not committed (plus uncommitted changes)* |
| **Doc time** | 26-Dec-2026 |

## Overview

First and last value of a format in `[min_, max_)`.

## Pseudocode

```text
first, last ← min_, max_ rounded to the format                                  # [1]
if first < min_: first ← next value                                             # [2]
while last ≥ max_: last ← previous value                                        # [3]
```

## Implementation

```python
def _ieee_bounds(min_: float, max_: float, bits: int) -> tuple[float, float]:
    # [step 1]
    first, last = _ieee_round(min_, bits), _ieee_round(max_, bits)
    # [step 2]
    if first < min_:
        first = _ieee_from_ordinal(_ieee_to_ordinal(first, bits) + 1, bits)
    # [step 3]
    while last >= max_:  # twice for a zero, as -0.0 is not below 0.0
        last = _ieee_from_ordinal(_ieee_to_ordinal(last, bits) - 1, bits)
    return first, last
```
