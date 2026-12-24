# _swap

| 🖌️ |  |
| --- | --- |
| **Source** | [`operators/macro_bunch_xovers.py`](https://github.com/cad-polito-it/byron/blob/alpha/src/byron/operators/macro_bunch_xovers.py) |
| **Code time** | 24-Dec-2026 12:56:41 |
| **Commit** | [`ff19574`](https://github.com/cad-polito-it/byron/commit/ff19574a683a44e6d08eaf9677da57b21986619f) *style(src): annotate and document the code, and keep the earlier fixes* |
| **Doc time** | 24-Dec-2026 13:35:13 |

## Overview

Swaps macros in the same positions of two bunches. A position `i` that both bunches have is drawn, and the `i`-th macro of each bunch goes to the other; more positions, never the same twice, are swapped while a random draw is below `strength`, until none is left. The sizes of the bunches do not change. The pair of bunches is chosen among those with the same context (`limit_context`) and at least one macro each. Raises [`ByronOperatorFailure`](../../user_messages/exception/ByronOperatorFailure.md) if there is no compatible pair, if the offspring equal their parents (dropped by the wrapper), or if a reference cannot get a new target. Used by `macro_bunch_swap_*`.

## Pseudocode

```text
draw(n1, n2, size):                                                      # [1]
    plan1 ← [(0, i)] for i < n1; plan2 ← [(1, i)] for i < n2             # [1]
    positions ← 0 … min(n1, n2) − 1                                      # [1]
    repeat: i ← a random position, removed from the list                 # [2]
            swap plan1[i] and plan2[i]                                   # [2]
            if no positions left or random ≥ strength: return plans      # [3]
return _crossover(parent1, parent2, limit_context, accept n1 > 0 and n2 > 0, draw)   # [4]
```

## Implementation

```python
def _swap(
    parent1: Individual, parent2: Individual, strength: float = 1.0, *, limit_context: int | None
) -> list[Individual]:
    def draw(n1: int, n2: int, size: tuple[int, int]) -> tuple[_Plan, _Plan]:
        # [step 1]
        plan1, plan2 = [(0, i) for i in range(n1)], [(1, i) for i in range(n2)]
        positions = list(range(min(n1, n2)))
        while True:
            # [step 2]
            i = positions.pop(rrandom.random_int(0, len(positions)))
            plan1[i], plan2[i] = plan2[i], plan1[i]
            # [step 3]
            if not positions or rrandom.random_float(0, 1) >= strength:
                return plan1, plan2

    # [step 4]
    return _crossover(parent1, parent2, limit_context, lambda n1, n2, size: n1 > 0 and n2 > 0, draw)
```
