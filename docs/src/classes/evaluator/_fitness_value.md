# _fitness_value

Private function, defined in `src/byron/classes/evaluator.py`.

## Overview

Gives the number that stands for a fitness in the statistics of `EvaluatorABC._record_evaluation`: the value of a numeric fitness (`Integer`, `Float`, `Scalar`), or, for a vector, its first component, recursively, which is the most important one for a `Lexicographic`. It returns `None` if there is no number to take (an empty vector). Added on 21-Dec-2026.

## Pseudocode

```text
while fitness is not a number:                            # (1)
    first ← first component of fitness, or None           # (1)
    if first = None: return None                          # (2)
    fitness ← first                                       # (1)
return float(fitness)                                     # (3)
```

## Steps

1. While the fitness is not a number, replace it with its first component.
2. If it has none, there is nothing to take: return `None`.
3. Return the number as a `float`.
