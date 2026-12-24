# macro_bunch_uniform_approx_2

Crossover.

| | |
| --- | --- |
| Source | `operators/macro_bunch_xovers.py` |
| Code last changed | `7766d17`, 2026-12-21, version 0.8a2.dev0 (feat(operators)!: replace the crossovers with macro-bunch and frame xovers) |
| Page written | 2026-12-24 |


## Overview

Crossover (`num_parents=2`): uniform crossover of bunches of the same size between two macro bunches that have the same last three classes (the bunch and its two nearest ancestors) (`limit_context=3`), one in each parent. The work is done by [`_uniform`](_uniform.md); see there for the pairs of bunches that qualify, the plans of the offspring, the handling of references and the failures. It returns the two offspring; one that equals a parent is dropped by the `@genetic_operator` wrapper. The `strength` and the other arguments are passed to `_uniform`. The four variants of each crossover differ only in `limit_context`: `_exact` (`None`, the whole TypePath), `_approx_1` (2), `_approx_2` (3) and `_any` (1). The TypePath always ends with the class of the bunch, so bunches of different classes are never mixed.

## Pseudocode

```text
return _uniform(parent1, parent2, [strength,] limit_context=3)    # [1]
```

## Implementation

```python
@genetic_operator(num_parents=2)
def macro_bunch_uniform_approx_2(parent1, parent2, *args, strength=1.0, **kwargs) -> list[Individual]:
    # [step 1]
    return _uniform(parent1, parent2, *args, strength=strength, **(kwargs | {'limit_context': 3}))
```
