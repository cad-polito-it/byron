# _timed_call

Private function, defined in `src/byron/classes/evaluator.py`.

## Overview

Calls a fitness function on a phenotype and returns its fitness together with the wall-clock seconds the call took, so that `PythonEvaluator` records the time of each evaluation wherever it runs: in the main thread, in a pool thread, or in a `joblib` process. It is defined at module level so that `joblib` can pickle it. An exception of the function is not caught: it reaches the caller and the evaluation is not recorded. Added on 21-Dec-2026.

## Pseudocode

```text
start ← perf_counter()                 # (1)
fitness ← function(phenotype)          # (2)
return (fitness, perf_counter() − start)  # (3)
```

## Steps

1. Start the clock (`time.perf_counter`).
2. Call the fitness function on the phenotype.
3. Return the fitness and the seconds elapsed since step 1.
