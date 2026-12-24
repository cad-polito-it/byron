# _one_cut_equal

Function.

| | |
| --- | --- |
| Source | `operators/macro_bunch_xovers.py` |
| Code last changed | `ff19574`, 2026-12-24, version 0.8a2.dev0 (style(src): annotate and document the code, and keep the earlier fixes) |
| Page written | 2026-12-24 |


## Overview

One-cut crossover of two bunches of the same size (at least two macros). A cut `P`, strictly inside the bunches, is drawn: the first offspring takes the macros of the first bunch before `P`, then those of the second bunch from `P` on; the second offspring takes the other macros. Raises [`ByronOperatorFailure`](../../user_messages/exception/ByronOperatorFailure.md) if no pair of bunches of the same size qualifies, if the offspring equal their parents, or if a reference cannot get a new target. Used by `macro_bunch_one_cut_equal_*`.

## Pseudocode

```text
draw(n1, n2, size):                                                         # [1]
    cut ← random int in [1, n1)                                             # [1]
    plan1 ← parent1[:cut] + parent2[cut:]; plan2 ← parent2[:cut] + parent1[cut:]   # [2]
return _crossover(…, accept n1 = n2 ≥ 2, draw)                              # [3]
```

## Implementation

```python
def _one_cut_equal(parent1: Individual, parent2: Individual, *, limit_context: int | None) -> list[Individual]:
    def draw(n1: int, n2: int, size: tuple[int, int]) -> tuple[_Plan, _Plan]:
        # [step 1]
        cut = rrandom.random_int(1, n1)
        # [step 2]
        return _join((0, 0, cut), (1, cut, n2)), _join((1, 0, cut), (0, cut, n1))

    # [step 3]
    return _crossover(parent1, parent2, limit_context, lambda n1, n2, size: n1 == n2 >= 2, draw)
```
