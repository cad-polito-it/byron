# _individual_summary

| 🖌️ |  |
| --- | --- |
| **Source** | [`ea/simple_ea.py`](https://github.com/cad-polito-it/byron/blob/alpha/src/byron/ea/simple_ea.py) |
| **Code time** | 24-Dec-2026 12:56:41 |
| **Commit** | [`ff19574`](https://github.com/cad-polito-it/byron/commit/ff19574a683a44e6d08eaf9677da57b21986619f) *style(src): annotate and document the code, and keep the earlier fixes* |
| **Doc time** | 24-Dec-2026 14:00:13 |

## Overview

Describes the best individual of a population (the first, since it is sorted): its id, the generation of its birth (⚝), its fitness and its Δ𝐻, i.e., the variation of the entropy of the population that it causes ([`Population.delta_entropies`](../../classes/population/Population.md#delta_entropies)). Used by [`_new_best`](_new_best.md) and [`simple_ea`](simple_ea.md), as in `𝐢87 ⚝3 ┈ 70Ƒ ┈ Δ𝐻 +0.0123`.

## Implementation

```python
def _individual_summary(population: Population) -> str:
    best = population[0]
    return f"𝐢{best.id} ⚝{best.age.birth} ┈ {best.fitness} ┈ Δ𝐻 {population.delta_entropies[0]:+.4f}"
```
