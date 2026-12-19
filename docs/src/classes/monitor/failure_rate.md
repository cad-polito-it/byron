> This file is part of [**Byron v0.8**](https://pypi.org/project/byron/)\
> Copyright ©️ 2023-26 Giovanni Squillero and Alberto Tonda\
> SPDX-License-Identifier: [Apache-2.0](https://opensource.org/license/apache-2-0/)

# failure_rate

Decorator, defined in `src/byron/classes/monitor.py`.

## Overview

Wraps a function to monitor how often it fails, and emits sporadic performance warnings when the failure rate is above 90%. A call fails if it raises `ByronOperatorFailure` or returns a falsy value (`None`, `False`, `0`, an empty collection). The counts are global and kept per function for the whole process. It decorates every genetic operator (through `@genetic_operator`) and the unroll helpers.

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
        if F / T > 0.9 and T ∈ {10², 10³, …, 10⁹}: performance_warning(…)   # (4)
    if exception: raise exception                                           # (5)
    return result                                                           # (5)
```

## Steps

1. At decoration time, build a wrapper that keeps the name and docstring of the function (`functools.wraps`).
2. At each call, run the function. A `ByronOperatorFailure` is caught and counted as a falsy result; any other exception propagates immediately and is not counted.
3. Count the call in the module-level counter `_STAT`, under the function and the truth value of the result.
4. If the call failed, compute the failures and the total; if more than 90% of the calls failed and the total is exactly a power of 10 between 100 and 10⁹, emit a `performance_warning` with the qualified name of the function, the rate and the number of successes. The check runs only on failures, so a warning is missed if the 100th call succeeds.
5. Re-raise the caught `ByronOperatorFailure`, if any; otherwise return the result unchanged.
