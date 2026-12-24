# swap_frame_exact

Crossover.

| | |
| --- | --- |
| Source | `operators/frame_xovers.py` |
| Code last changed | `7778310`, 2026-12-22, version 0.8a2.dev0 (feat(operators)!: drop the unused strength argument from crossovers) |
| Page written | 2026-12-24 |


## Overview

Crossover (`num_parents=2`) that swaps two subtrees whose roots have the same TypePath, from [`MacroZero`](../../classes/readymade_macros/MacroZero.md) to the node. It calls [`_swap_frame`](_swap_frame.md) with `limit_context=None`; see there for the choice of the nodes, the handling of references, and the failures. It returns the two offspring; one that equals a parent is dropped by the `@genetic_operator` wrapper. The four variants differ only in `limit_context`: `swap_frame_exact` (`None`), [`swap_frame_approx_1`](swap_frame_approx_1.md) (2), [`swap_frame_approx_2`](swap_frame_approx_2.md) (3) and [`swap_frame_any`](swap_frame_any.md) (1).

## Pseudocode

```text
return _swap_frame(parent1, parent2, limit_context=None)    # [1]
```

## Implementation

```python
@genetic_operator(num_parents=2)
def swap_frame_exact(parent1: Individual, parent2: Individual) -> list[Individual]:
    # [step 1]
    return _swap_frame(parent1, parent2, limit_context=None)
```
