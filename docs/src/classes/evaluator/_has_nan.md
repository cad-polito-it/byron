# _has_nan

| 🖌️ |  |
| --- | --- |
| **Source** | [`classes/evaluator.py`](https://github.com/cad-polito-it/byron/blob/alpha/src/byron/classes/evaluator.py) |
| **Code time** | 27-Dec-2026 14:47:20 |
| **Commit** | [`a7c3e09b`](https://github.com/cad-polito-it/byron/commit/a7c3e09bdaccbb20a658f85cbb664cf8f42ebbc9) *feat(evaluator): save the fitness calls in the statistics* (plus uncommitted changes) |
| **Doc time** | 27-Dec-2026 14:47:20 |

## Overview

Checks whether a fitness, or any component of a vector, recursively, is NaN: such a fitness breaks the comparisons between individuals, so it is recorded as a problem of kind `nan`.

## Implementation

```python
def _has_nan(fitness: FitnessABC) -> bool:
    if isinstance(fitness, float):
        return math.isnan(fitness)
    # vectors are iterable, scalars are not
    return any(_has_nan(f) for f in getattr(fitness, '__iter__', tuple)())
```
