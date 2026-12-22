# failure_rate

Decorator, defined in `src/byron/classes/monitor.py`.

## Overview

Wraps a function to monitor how often it aborts, and emits sporadic performance warnings when the abort rate is above 90%. A call aborts if it raises `ByronOperatorFailure` or returns a falsy value (`None`, `False`, `0`, an empty collection). For a genetic operator, this is an abort, not a failure, which is about the fitness of the offspring; the warning says "abort rate" since 22-Dec-2026, when the first one also moved from 100 to 1,000 calls. The counts are global and kept per function for the whole process. It decorates every genetic operator (through `@genetic_operator`) and the unroll helpers.

## Pseudocode

```text
failure_rate(func):
    return wrapper                                                          # (1)

wrapper(*args, **kwargs):
    exception ← None
    try: result ← func(*args, **kwargs)                                     # (2)
    on ByronOperatorFailure e: result ← False;  exception ← e              # (2)
    _STAT[(func, bool(result))] += 1                                        # (3)
    if not result:                                                          # (4)
        F ← _STAT[(func, False)];  S ← _STAT[(func, True)];  T ← F + S      # (4)
        if F / T > 0.9 and T ∈ {10³, 10⁴, …, 10⁹}: performance_warning(…)   # (4)
    if exception: raise exception                                           # (5)
    return result                                                           # (5)
```

## Steps

1. At decoration time, build a wrapper that keeps the name and docstring of the function (`functools.wraps`).
2. At each call, run the function. A `ByronOperatorFailure` is caught and counted as a falsy result; any other exception propagates immediately and is not counted.
3. Count the call in the module-level counter `_STAT`, under the function and the truth value of the result.
4. If the call aborted, compute the aborts and the total; if more than 90% of the calls aborted and the total is exactly a power of 10 between 1,000 and 10⁹, emit a `performance_warning` with the qualified name of the function, the abort rate and the number of calls (*The abort rate of 'f' is 100% out of 1,000 calls*). The check runs only on aborts, so a warning is missed if the 1,000th call gives a result.
5. Re-raise the caught `ByronOperatorFailure`, if any; otherwise return the result unchanged.
