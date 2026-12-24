# fitness_function

| 🖌️ |  |
| --- | --- |
| **Source** | [`registry.py`](https://github.com/cad-polito-it/byron/blob/alpha/src/byron/registry.py) |
| **Code time** | 24-Dec-2026 12:56:41 |
| **Commit** | [`ff19574`](https://github.com/cad-polito-it/byron/commit/ff19574a683a44e6d08eaf9677da57b21986619f) *style(src): annotate and document the code, and keep the earlier fixes* |
| **Doc time** | 24-Dec-2026 13:35:13 |

## Overview

A decorator that registers a function as a fitness function: its result is converted to a [`FitnessABC`](../classes/fitness/FitnessABC.md) with `type_` ([`make_fitness`](../fitness/basic/make_fitness.md) by default), appended to a [`FitnessLog`](../fitness_log/FitnessLog.md) of the calls (`backend` and `max_log_size`), and returned. It can be used bare (`@fitness_function`) or with arguments (`@fitness_function(type_=…)`). The wrapper is tagged with `BYRON_TAG` and the type `fitness_function`, and recorded in `FITNESS_FUNCTIONS` under the module and the qualified name of the function.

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

    if func is None:
        # [step 5]
        # called with args... let's roll again
        return lambda f: fitness_function(f, type_=type_, backend=backend, max_log_size=max_log_size)
    else:
        # [step 6]
        FITNESS_FUNCTIONS[(func.__module__, getattr(func, '__qualname__', repr(func)))] = wrapper
        return wrapper
```
