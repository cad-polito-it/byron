> This file is part of [**Byron v0.8**](https://pypi.org/project/byron/)\
> Copyright ©️ 2023-26 Giovanni Squillero and Alberto Tonda\
> SPDX-License-Identifier: [Apache-2.0](https://opensource.org/license/apache-2-0/)

# PythonEvaluator.__str__

Method of `PythonEvaluator`, defined in `src/byron/classes/evaluator.py`.

## Overview

Describes the evaluator by its class, its backend and its fitness function, e.g. `PythonEvaluator/ThreadPool❬fitness❭`.

## Pseudocode

```text
if no backend: return 'PythonEvaluator❬' + name + '❭'                   # (1)
if backend = 'thread_pool': return 'PythonEvaluator/ThreadPool❬' + name + '❭'  # (1)
if backend = 'joblib': return 'PythonEvaluator/JobLib❬' + name + '❭'    # (1)
raise NotImplementedError                                               # (2)
```

## Steps

1. Return the description for the sequential, thread and `joblib` backends.
2. Raise `NotImplementedError` for an unknown backend.
