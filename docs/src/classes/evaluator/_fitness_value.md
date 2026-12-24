# _fitness_value

| 🖌️ |  |
| --- | --- |
| **Source** | [`classes/evaluator.py`](https://github.com/cad-polito-it/byron/blob/alpha/src/byron/classes/evaluator.py) |
| **Code time** | 22-Dec-2026 12:51:10 |
| **Commit** | [`9cb168e`](https://github.com/cad-polito-it/byron/commit/9cb168ea1c7a260c4056acc5e5a5473ba89432d7) *feat(evaluator): add evaluation statistics with a fitness and a time table* |
| **Doc time** | 24-Dec-2026 10:08:27 |

## Overview

Gives the number that stands for a fitness in the statistics: a numeric fitness is itself; a vector stands for its first component (the main goal), recursively. Returns `None` if there is no number to take (e.g., an empty vector). Used by [`EvaluatorABC._record_evaluation`](EvaluatorABC.md).

## Pseudocode

```text
while fitness is not a number:                      # [1]
    first ← first component of fitness, or ∅        # [2]
    if first = ∅: return ∅                          # [3]
    fitness ← first                                 # [4]
return float(fitness)                               # [5]
```

## Implementation

```python
def _fitness_value(fitness: FitnessABC) -> float | None:
    # [step 1]
    while not isinstance(fitness, (int, float)):
        # [step 2]
        # vectors are iterable, and their first component is the main goal
        first = next(iter(fitness), None) if hasattr(fitness, '__iter__') else None
        # [step 3]
        if first is None:
            return None
        # [step 4]
        fitness = first
    # [step 5]
    return float(fitness)
```
