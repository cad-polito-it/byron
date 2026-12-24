# swap_frame_approx_2

Crossover.

| 🖌️ |  |
| --- | --- |
| **Source** | [`operators/frame_xovers.py`](https://github.com/cad-polito-it/byron/blob/alpha/src/byron/operators/frame_xovers.py) |
| **Code time** | 22-Dec-2026 16:26:12 |
| **Commit** | [`7778310`](https://github.com/cad-polito-it/byron/commit/7778310f9b775f16ec53fe198f03a1da299954b1) *feat(operators)!: drop the unused strength argument from crossovers* |
| **Doc time** | 24-Dec-2026 10:08:27 |

## Overview

Crossover (`num_parents=2`) that swaps two subtrees whose roots have the same last three classes: those of the root and of its two nearest ancestors. It calls [`_swap_frame`](_swap_frame.md) with `limit_context=3`; see there for the choice of the nodes, the handling of references, and the failures. It returns the two offspring; one that equals a parent is dropped by the `@genetic_operator` wrapper. The four variants differ only in `limit_context`: [`swap_frame_exact`](swap_frame_exact.md) (`None`), [`swap_frame_approx_1`](swap_frame_approx_1.md) (2), `swap_frame_approx_2` (3) and [`swap_frame_any`](swap_frame_any.md) (1).

## Pseudocode

```text
return _swap_frame(parent1, parent2, limit_context=3)    # [1]
```

## Implementation

```python
@genetic_operator(num_parents=2)
def swap_frame_approx_2(parent1: Individual, parent2: Individual) -> list[Individual]:
    # [step 1]
    return _swap_frame(parent1, parent2, limit_context=3)
```
