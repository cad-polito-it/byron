# _new_best

| 🖌️ |  |
| --- | --- |
| **Source** | [`ea/simple_ea.py`](https://github.com/cad-polito-it/byron/blob/alpha/src/byron/ea/simple_ea.py) |
| **Code time** | 24-Dec-2026 12:56:41 |
| **Commit** | [`ff19574`](https://github.com/cad-polito-it/byron/commit/ff19574a683a44e6d08eaf9677da57b21986619f) *style(src): annotate and document the code, and keep the earlier fixes* |
| **Doc time** | 24-Dec-2026 13:35:13 |

## Overview

Logs, at level INFO, the best individual of a population (the first, since it is sorted), with its fitness, the generation and the number of fitness calls so far. It does nothing, and builds no description, if INFO is disabled. Called by [`simple_ea`](simple_ea.md) after the initialization and whenever the best improves.

## Pseudocode

```text
if INFO is disabled: return                                           # [1]
log the description of population[0], the generation, the fitness calls   # [2]
```

## Implementation

```python
def _new_best(population: Population, evaluator: EvaluatorABC) -> None:
    # [step 1]
    # describing an individual is costly
    if not byron_logging.is_enabled_for(byron_logging.INFO):
        return
    # [step 2]
    byron_logging.info(
        "SimpleEA: 🍀 %s [🕓 G: %s  f(): %s]",
        population[0].describe(include_fitness=True, include_structure=False, include_age=True, include_lineage=False),
        f'{population.generation:,}',
        f'{evaluator.fitness_calls:,}',
    )
```
