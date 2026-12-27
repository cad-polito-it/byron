# _parse_output

| 🖌️ |  |
| --- | --- |
| **Source** | [`classes/evaluator.py`](https://github.com/cad-polito-it/byron/blob/alpha/src/byron/classes/evaluator.py) |
| **Code time** | 27-Dec-2026 14:47:20 |
| **Commit** | [`a7c3e09b`](https://github.com/cad-polito-it/byron/commit/a7c3e09bdaccbb20a658f85cbb664cf8f42ebbc9) *feat(evaluator): save the fitness calls in the statistics* (plus uncommitted changes) |
| **Doc time** | 27-Dec-2026 14:47:20 |

## Overview

Turns the output of an external command into a fitness: every whitespace-separated token is a `float`, so one number gives a [`Scalar`](../../fitness/basic/Scalar.md) and several a [`Lexicographic`](../../fitness/basic/Lexicographic.md). Raises `ValueError` if there are no numbers, or something else. Used by all the external evaluators, except by a [`MakefileEvaluator`](MakefileEvaluator.md) with a `stdout_cleaner`.

## Implementation

```python
def _parse_output(output: str) -> FitnessABC:
    value = [float(r) for r in output.split()]
    if not value:
        raise ValueError("no numbers")
    return make_fitness(value[0] if len(value) == 1 else value)
```
