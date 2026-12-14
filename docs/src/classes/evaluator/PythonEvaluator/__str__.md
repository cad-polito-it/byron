# PythonEvaluator.__str__

Method of `PythonEvaluator`, defined in `/src/byron/classes/evaluator.py`.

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
