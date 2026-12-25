# failure_rate

| 🖌️ |  |
| --- | --- |
| **Source** | [`classes/monitor.py`](https://github.com/cad-polito-it/byron/blob/alpha/src/byron/classes/monitor.py) |
| **Code time** | 24-Dec-2026 12:56:41 |
| **Commit** | [`ff19574`](https://github.com/cad-polito-it/byron/commit/ff19574a683a44e6d08eaf9677da57b21986619f) *style(src): annotate and document the code, and keep the earlier fixes* |
| **Doc time** | 24-Dec-2026 13:35:13 |

## Overview

A decorator that generates sporadic performance warnings if the abort rate of a function is above 90%. A call aborts if it raises a [`ByronOperatorFailure`](../../user_messages/exception/ByronOperatorFailure.md), or if the returned value is false (`False`, `0`, `None`, an empty collection); the exception is raised again after counting. The counters are global, by function, and the warning is given when the number of calls is 1,000, 10,000, and so on up to 10^9. [`genetic_operator`](../../registry/genetic_operator.md) applies it to the operators; for an operator a call without a result is an abort, not a failure, which is about the fitness of the offspring.

## Pseudocode

```text
try: result ← func(...); on ByronOperatorFailure: result ← False, remember the exception   # [1]
count (func, bool(result))                                                                 # [2]
if ¬result: failures, successes ← counts; total ← their sum                                # [3]
    if failures / total > 0.9 ∧ total = 10^n (3 ≤ n < 10): warn the abort rate            # [4]
if there was an exception: raise it, else return result                                    # [5]
```

## Implementation

```python
def failure_rate(func: Any) -> Any:
    @wraps(func)
    def wrapper(*args: Any, **kwargs: Any) -> Any:
        exception = None
        # [step 1]
        try:
            result = func(*args, **kwargs)
        except ByronOperatorFailure as e:
            result = False
            exception = e

        # [step 2]
        _STAT[(func, bool(result))] += 1

        if not result:
            # [step 3]
            # failures are `None`, `False`, and `0` (note that root is node 0)
            failures = _STAT[(func, False)]
            successes = _STAT[(func, True)]
            total = failures + successes
            # [step 4]
            # NOTE[GX]: for a genetic operator, a call without a result
            # is an abort, not a failure, which is about the fitness of the
            # offspring; the first warning is at 1,000 calls (22-dec-2026)
            if failures / total > 0.9 and any(total == 10**n for n in range(3, 10)):
                performance_warning(
                    f"The abort rate of '{func.__qualname__}' is {100 * failures / total:g}% out of {total:,} calls"
                )
        # [step 5]
        if exception:
            raise exception
        else:
            return result

    return wrapper
```
