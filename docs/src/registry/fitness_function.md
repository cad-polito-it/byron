# fitness_function

| 🖌️ |  |
| --- | --- |
| **Source** | [`registry.py`](https://github.com/cad-polito-it/byron/blob/alpha/src/byron/registry.py) |
| **Code time** | 27-Dec-2026 14:47:59 |
| **Commit** | [`7494224`](https://github.com/cad-polito-it/byron/commit/7494224b9b71c142c5263060da970ba593dcb94b) *feat(python): make Byron compatible with Python 3.13* (plus uncommitted changes) |
| **Doc time** | 27-Dec-2026 14:47:59 |

## Overview

A decorator that registers a function as a fitness function: its result is converted to a [`FitnessABC`](../classes/fitness/FitnessABC.md) with `type_` ([`make_fitness`](../fitness/basic/make_fitness.md) by default), appended to a [`FitnessLog`](../fitness_log/FitnessLog.md) of the calls (`backend` and `max_log_size`), and returned. It can be used bare (`@fitness_function`) or with arguments (`@fitness_function(type_=…)`). The wrapper is tagged with `BYRON_TAG` and the type `fitness_function`, keeps `type_` as `to_fitness`, and is recorded in `FITNESS_FUNCTIONS` under the module and the qualified name of the function.

## Pseudocode

```text
type_ ← make_fitness if None                                           # [1]
log_ ← FitnessLog(backend, max_log_size)                               # [2]
wrapper(*args, log, **kwargs): result ← type_(func(...)); log += result; return result   # [3]
tag the wrapper                                                        # [4]
if func = None: return a decorator with the same arguments             # [5]
register the wrapper in FITNESS_FUNCTIONS; return it                   # [6]
```

## Implementation

```python
def fitness_function(
    func: Callable[..., Any] | None = None,
    /,
    *,
    type_: Callable[[Any], FitnessABC] | None = None,
    backend: str | None = 'list',
    max_log_size: int | None = FitnessLog.DEFAULT_MAX_SIZE,
) -> Callable[..., Any]:
    # [step 1]
    if type_ is None:
        type_ = lambda f: fitness.make_fitness(f)
    # [step 2]
    # one log for the function
    log_ = FitnessLog(backend, max_size=max_log_size)

    # [step 3]
    @wraps(func)
    def wrapper(*args: Any, log: FitnessLog = log_, **kwargs: Any) -> FitnessABC:
        result = type_(func(*args, **kwargs))
        log += result
        return result

    # [step 4]
    wrapper._byron_ = BYRON_TAG
    wrapper.type = FITNESS_FUNCTION
    # NOTE[GX]: for the default result of an evaluator (27-dec-2026)
    wrapper.to_fitness = type_

    if func is None:
        # [step 5]
        # called with args... let's roll again
        return lambda f: fitness_function(f, type_=type_, backend=backend, max_log_size=max_log_size)
    else:
        # [step 6]
        FITNESS_FUNCTIONS[(func.__module__, getattr(func, '__qualname__', repr(func)))] = wrapper
        return wrapper
```
