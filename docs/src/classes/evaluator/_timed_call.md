# _timed_call

Function.

| | |
| --- | --- |
| Source | `classes/evaluator.py` |
| Code last changed | `9cb168e`, 2026-12-22, version 0.8a2.dev0 (feat(evaluator): add evaluation statistics with a fitness and a time table) |
| Page written | 2026-12-24 |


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
