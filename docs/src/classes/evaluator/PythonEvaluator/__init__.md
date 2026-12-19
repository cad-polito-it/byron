> This file is part of [**Byron v0.8**](https://pypi.org/project/byron/)\
> Copyright ©️ 2023-26 Giovanni Squillero and Alberto Tonda\
> SPDX-License-Identifier: [Apache-2.0](https://opensource.org/license/apache-2-0/)

# PythonEvaluator.__init__

Method of `PythonEvaluator`, defined in `src/byron/classes/evaluator.py`.

## Overview

Creates an evaluator that calls a Python fitness function on the phenotype of each individual. The function must be decorated with `@byron.fitness_function`. `backend` selects the parallelism: `None` for sequential calls, `'thread_pool'` for threads, `'joblib'` for processes. The common options `strip_phenotypes` and `max_workers` are passed through `kwargs`.

## Pseudocode

```text
EvaluatorABC.__init__(self, **kwargs)                                    # (1)
assert get_byron_type(fitness_function) = FITNESS_FUNCTION               # (2)
if not backend or (max_workers is not None and max_workers < 2):         # (3)
    backend ← '';  self._max_workers ← 1                                 # (3)
store fitness_function, backend and the function's qualified name        # (4)
```

## Steps

1. Initialize the common options.
2. In paranoia mode, check that the function was registered with `@byron.fitness_function`.
3. With no backend, or with fewer than 2 workers, evaluate sequentially.
4. Store the function, the backend and the function's `__qualname__`, used in the description and as the prefix of thread names. An unknown backend is accepted here and fails at evaluation.
