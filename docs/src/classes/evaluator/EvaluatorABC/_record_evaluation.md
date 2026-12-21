# EvaluatorABC._record_evaluation

Method of `EvaluatorABC`, defined in `src/byron/classes/evaluator.py`.

## Overview

Records one evaluation for `stats`: how many seconds it took and whether it failed. The subclasses call it from the main thread, so no lock is needed; for now only `ParallelScriptEvaluator.evaluate_population` does. Added on 21-Dec-2026.

## Pseudocode

```text
self._eval_times += [elapsed]          # (1)
self._eval_failures += 1 if failed     # (2)
```

## Steps

1. Append the time to the times of the instance; their number is the number of evaluated individuals.
2. If the evaluation failed (see `_failure`), count the failure.
