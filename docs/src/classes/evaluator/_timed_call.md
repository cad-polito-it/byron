# _timed_call

| 🖌️ |  |
| --- | --- |
| **Source** | [`classes/evaluator.py`](https://github.com/cad-polito-it/byron/blob/alpha/src/byron/classes/evaluator.py) |
| **Code time** | 27-Dec-2026 14:47:20 |
| **Commit** | [`a7c3e09b`](https://github.com/cad-polito-it/byron/commit/a7c3e09bdaccbb20a658f85cbb664cf8f42ebbc9) *feat(evaluator): save the fitness calls in the statistics* (plus uncommitted changes) |
| **Doc time** | 27-Dec-2026 14:47:20 |

## Overview

Calls a fitness function on a phenotype and returns the fitness, the seconds the call took, and the exception, if any, with its traceback: it is returned, not raised, so that the caller knows which individual caused it. It is module-level so that `joblib` can pickle it, and each call is timed in its own worker, for the statistics of [`PythonEvaluator`](PythonEvaluator.md). The time of a failed call does not include the formatting of the traceback.

## Pseudocode

```text
start ← now                                                  # [1]
try: return function(phenotype), now − start, ∅              # [2]
on Exception: return ∅, now − start, (exception, traceback)  # [3]
```

## Implementation

```python
def _timed_call(
    function: Callable[[str], FitnessABC], phenotype: str, is_remote: bool = False
) -> tuple[FitnessABC | None, float, tuple[Exception, str] | None]:
    # NOTE[GX]: time each call in its own worker, for the statistics of the
    # PythonEvaluator (21-dec-2026)
    # [step 1]
    start = time.perf_counter()
    try:
        # [step 2]
        fitness = function(phenotype)
        return fitness, time.perf_counter() - start, None
    except Exception as problem:
        # [step 3]
        elapsed = time.perf_counter() - start  # without the traceback
        # NOTE[GX]: return the exception, for the log of the problems
        # (27-dec-2026)
        return None, elapsed, (_portable(problem) if is_remote else problem, traceback.format_exc())
```
