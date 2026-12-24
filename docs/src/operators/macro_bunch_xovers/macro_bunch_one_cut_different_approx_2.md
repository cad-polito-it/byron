# macro_bunch_one_cut_different_approx_2

Crossover.

| 🖌️ |  |
| --- | --- |
| **Source** | [`operators/macro_bunch_xovers.py`](https://github.com/cad-polito-it/byron/blob/alpha/src/byron/operators/macro_bunch_xovers.py) |
| **Code time** | 22-Dec-2026 16:26:12 |
| **Commit** | [`7778310`](https://github.com/cad-polito-it/byron/commit/7778310f9b775f16ec53fe198f03a1da299954b1) *feat(operators)!: drop the unused strength argument from crossovers* |
| **Doc time** | 24-Dec-2026 14:00:13 |

## Overview

Crossover (`num_parents=2`): one-cut crossover, with a cut in each bunch, between two macro bunches that have the same last three classes (the bunch and its two nearest ancestors) (`limit_context=3`), one in each parent. The work is done by [`_one_cut_different`](_one_cut_different.md); see there for the pairs of bunches that qualify, the plans of the offspring, the handling of references and the failures. It returns the two offspring; one that equals a parent is dropped by the `@genetic_operator` wrapper. The four variants of each crossover differ only in `limit_context`: `_exact` (`None`, the whole TypePath), `_approx_1` (2), `_approx_2` (3) and `_any` (1). The TypePath always ends with the class of the bunch, so bunches of different classes are never mixed.

## Pseudocode

```text
return _one_cut_different(parent1, parent2, limit_context=3)    # [1]
```

## Implementation

```python
@genetic_operator(num_parents=2)
def macro_bunch_one_cut_different_approx_2(parent1: Individual, parent2: Individual) -> list[Individual]:
    # [step 1]
    return _one_cut_different(parent1, parent2, limit_context=3)
```
