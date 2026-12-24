# _uniform

Function.

| | |
| --- | --- |
| Source | `operators/macro_bunch_xovers.py` |
| Code last changed | `7766d17`, 2026-12-21, version 0.8a2.dev0 (feat(operators)!: replace the crossovers with macro-bunch and frame xovers) |
| Page written | 2026-12-24 |


## Overview

Uniform crossover of two bunches of the same size (at least one macro). Each position of the first offspring takes, with probability `strength / 2`, the macro of the second bunch, and otherwise keeps the macro of the first; the second offspring takes the other macro of each position. With the default strength it is a classic uniform crossover. Raises [`ByronOperatorFailure`](../../user_messages/exception/ByronOperatorFailure.md) if no pair of bunches of the same size qualifies, if the offspring equal their parents (e.g., no position swapped), or if a reference cannot get a new target. Used by `macro_bunch_uniform_*`.

## Pseudocode

```text
swapped[i] ← random < strength / 2, for each position i < n1             # [1]
plan1[i] ← (1, i) if swapped[i] else (0, i)                              # [2]
plan2[i] ← (0, i) if swapped[i] else (1, i)                              # [2]
return _crossover(…, accept n1 = n2 > 0, draw)                           # [3]
```

## Implementation

```python
def _uniform(parent1, parent2, strength=1.0, *, limit_context) -> list[Individual]:
    def draw(n1, n2, size):
        # [step 1]
        swapped = [rrandom.random_float(0, 1) < strength / 2 for _ in range(n1)]
        # [step 2]
        plan1 = [(1, i) if s else (0, i) for i, s in enumerate(swapped)]
        plan2 = [(0, i) if s else (1, i) for i, s in enumerate(swapped)]
        return plan1, plan2

    # [step 3]
    return _crossover(parent1, parent2, limit_context, lambda n1, n2, size: n1 == n2 > 0, draw)
```
