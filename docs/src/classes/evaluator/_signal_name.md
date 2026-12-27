# _signal_name

| 🖌️ |  |
| --- | --- |
| **Source** | [`classes/evaluator.py`](https://github.com/cad-polito-it/byron/blob/alpha/src/byron/classes/evaluator.py) |
| **Code time** | 27-Dec-2026 14:47:20 |
| **Commit** | [`a7c3e09b`](https://github.com/cad-polito-it/byron/commit/a7c3e09bdaccbb20a658f85cbb664cf8f42ebbc9) *feat(evaluator): save the fitness calls in the statistics* (plus uncommitted changes) |
| **Doc time** | 27-Dec-2026 14:47:20 |

## Overview

Returns the name of the signal that killed a command (e.g. `SIGSEGV`), or `None` if none did, from its return code: Python gives the negated number of the signal, a shell gives 128 plus the number. Used by [`_failure`](_failure.md) to tell a crash from another failure.

## Implementation

```python
def _signal_name(returncode: int) -> str | None:
    number = -returncode if returncode < 0 else returncode - 128
    # NOTE[CC]: fix a crash on Linux, where `valid_signals()` also gives plain
    # ints, with no `.value`, for the real-time signals (27-dec-2026)
    try:
        return signal.Signals(number).name
    except ValueError:
        return None
```
