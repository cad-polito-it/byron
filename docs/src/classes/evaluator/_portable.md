# _portable

| 🖌️ |  |
| --- | --- |
| **Source** | [`classes/evaluator.py`](https://github.com/cad-polito-it/byron/blob/alpha/src/byron/classes/evaluator.py) |
| **Code time** | 27-Dec-2026 14:47:20 |
| **Commit** | [`a7c3e09b`](https://github.com/cad-polito-it/byron/commit/a7c3e09bdaccbb20a658f85cbb664cf8f42ebbc9) *feat(evaluator): save the fitness calls in the statistics* (plus uncommitted changes) |
| **Doc time** | 27-Dec-2026 14:47:20 |

## Overview

Returns an exception raised in another process as it is, if it survives being pickled and unpickled, or a `RuntimeError` with its type and message otherwise. It uses `cloudpickle`, as `joblib` does, if available. Used by [`_timed_call`](_timed_call.md).

## Implementation

```python
def _portable(error: Exception) -> Exception:
    try:
        from cloudpickle import dumps  # joblib uses it: it knows more classes
    except ImportError:
        from pickle import dumps
    try:
        # some exceptions can be pickled, but not unpickled
        pickle.loads(dumps(error))
    except Exception:
        return RuntimeError(f"{type(error).__name__}: {error}")
    return error
```
