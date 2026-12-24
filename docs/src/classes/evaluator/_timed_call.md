# _timed_call

| 🖌️ |  |
| --- | --- |
| **Source** | [`classes/evaluator.py`](https://github.com/cad-polito-it/byron/blob/alpha/src/byron/classes/evaluator.py) |
| **Code time** | 22-Dec-2026 12:51:10 |
| **Commit** | [`9cb168e`](https://github.com/cad-polito-it/byron/commit/9cb168ea1c7a260c4056acc5e5a5473ba89432d7) *feat(evaluator): add evaluation statistics with a fitness and a time table* |
| **Doc time** | 24-Dec-2026 10:08:27 |

## Overview

Calls a fitness function on a phenotype and measures its wall-clock time, returning the fitness and the seconds. It is module-level so that `joblib` can pickle it; each call is timed in its own worker, for the statistics of [`PythonEvaluator`](PythonEvaluator.md).

## Pseudocode

```text
start ← now                       # [1]
fitness ← function(phenotype)     # [2]
return fitness, now − start       # [3]
```

## Implementation

```python
def _timed_call(function, phenotype):
    # [step 1]
    start = time.perf_counter()
    # [step 2]
    fitness = function(phenotype)
    # [step 3]
    return fitness, time.perf_counter() - start
```
