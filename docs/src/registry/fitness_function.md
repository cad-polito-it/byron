> This file is part of [**Byron v0.8**](https://pypi.org/project/byron/)\
> Copyright ©️ 2023-26 Giovanni Squillero and Alberto Tonda\
> SPDX-License-Identifier: [Apache-2.0](https://opensource.org/license/apache-2-0/)

# fitness_function

Decorator, defined in `src/byron/registry.py`, exported as `byron.fitness_function`.

## Overview

Registers a function as a fitness function: the wrapper converts its result into a fitness object (with `make_fitness`, or with `type_` if given), records it in a `FitnessLog`, and tags the function so that `PythonEvaluator` accepts it. It can be used bare, `@fitness_function`, or with arguments, `@fitness_function(type_=…, max_log_size=…)`.

## Pseudocode

```text
if type_ is None: type_ ← make_fitness                                   # (1)
L ← FitnessLog(backend, max_size = max_log_size)                         # (2)
wrapper(*args, log = L, **kwargs):                                       # (3)
    r ← type_(func(*args, **kwargs))                                     # (3)
    log += r                                                             # (3)
    return r                                                             # (3)
wrapper._byron_ ← BYRON_TAG;  wrapper.type ← FITNESS_FUNCTION            # (4)
if func is None: return (f ↦ fitness_function(f, type_, backend, max_log_size))  # (5)
registry.FITNESS_FUNCTIONS[(module, qualified name of func)] ← wrapper  # (6)
return wrapper                                                           # (6)
```

## Steps

1. Default the conversion to `make_fitness`, which turns an `int` into `Integer`, a `float` into `Scalar` and a sequence into `Lexicographic` (known bug M1 for other types).
2. Create the log of the fitness values, a bounded deque of 10,000 entries by default.
3. The wrapper calls the function, converts the result, appends it with a timestamp to the log, and returns it. The log is a keyword argument with a default, so a caller can pass its own `log`.
4. Tag the wrapper as a Byron fitness function.
5. When the decorator is called with arguments only (`func` is `None`), return a decorator that applies them; the wrapper and the log built in this call are discarded.
6. Otherwise register the wrapper in `registry.FITNESS_FUNCTIONS`, under the module and the qualified name of the function, so that `byron.sysinfo.fitness_functions` lists it (before 17-Dec-2026 it was registered nowhere, known bug H4), and return it.
