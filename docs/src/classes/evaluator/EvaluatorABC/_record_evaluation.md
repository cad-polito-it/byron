# EvaluatorABC._record_evaluation

Method of `EvaluatorABC`, defined in `src/byron/classes/evaluator.py`.

## Overview

Records one evaluation for `fitness_stats` and `time_stats`: how many seconds it took, whether it failed, and its fitness. The subclasses call it from the main thread, so no lock is needed: `PythonEvaluator.evaluate_population` and `ParallelScriptEvaluator.evaluate_population` do. The fitness of a failure is not recorded, because it is a default, not a result; the fitness is stored as a number (`_fitness_value`). Added on 21-Dec-2026.

## Pseudocode

```text
self._eval_times += [elapsed]                          # (1)
self._eval_failures += 1 if failed                     # (2)
if fitness ≠ None and not failed:                      # (3)
    v ← _fitness_value(fitness)                        # (3)
    if v ≠ None: self._eval_fitness += [v]             # (3)
```

## Steps

1. Append the time to the times of the instance; their number is the number of evaluated individuals.
2. If the evaluation failed (see `_failure`), count the failure.
3. If there is a fitness and the evaluation did not fail, append its number to the fitness values of the instance.
