# EvaluatorABC._fallback

Private method of `EvaluatorABC`, defined in `src/byron/classes/evaluator.py`.

## Overview

Gives the result of a failed external evaluation: the `default_result` of the evaluator, so that the run goes on. Without a `default_result`, it raises `ValueError` instead, so that a failure is never silently turned into a fitness. `MakefileEvaluator`, `ScriptEvaluator` and `ParallelScriptEvaluator` use it. Added on 17-Dec-2026, with the fix of known bug M6: before, a failure of the first two always stopped the run.

## Pseudocode

```text
D ← the evaluator's _default_result, '' if it has none                      # (1)
if D: log debug 'failed to evaluate <what> (<reason>)';  log debug details;  return D # (2)
log error with the command, the directory, the reason and the standard error  # (3)
raise ValueError, suggesting to set default_result                          # (3)
```

## Steps

1. Read the default result; an evaluator that does not define one has none.
2. With a default result, log the failure, and the command, the directory and the standard error, at DEBUG level (the failure was at INFO until 20-Dec-2026), then return it. The caller parses it as if the program had printed it.
3. Without one, log the details at ERROR level and raise `ValueError`, naming what failed and why, and suggesting `default_result`.
