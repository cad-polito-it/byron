# _new_best

Function.

| | |
| --- | --- |
| Source | `ea/simple_ea.py` |
| Code last changed | `3ae8469`, 2026-12-22, version 0.8a2.dev0 (feat(ea): adapt the strength and the tournament size with the parameter picker) |
| Page written | 2026-12-24 |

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
