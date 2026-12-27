# _failure

| 🖌️ |  |
| --- | --- |
| **Source** | [`classes/evaluator.py`](https://github.com/cad-polito-it/byron/blob/alpha/src/byron/classes/evaluator.py) |
| **Code time** | 27-Dec-2026 14:47:20 |
| **Commit** | [`a7c3e09b`](https://github.com/cad-polito-it/byron/commit/a7c3e09bdaccbb20a658f85cbb664cf8f42ebbc9) *feat(evaluator): save the fitness calls in the statistics* (plus uncommitted changes) |
| **Doc time** | 27-Dec-2026 14:47:20 |

## Overview

Tells why an external evaluation failed, as the kind of the problem and the reason, or returns `None` if it did not. The kinds are those of [`ProblemLog`](../problems/ProblemLog.md): `timeout`, `crash` (killed by a signal, see [`_signal_name`](_signal_name.md)), `exit-status` and `no-output`. Used by the script and makefile evaluators.

## Pseudocode

```text
if returncode = ∅: return timeout, stderr                      # [1]
if returncode ≠ 0: return crash if a signal, else exit-status  # [2]
if stdout is blank: return no-output                           # [3]
return ∅                                                       # [4]
```

## Implementation

```python
def _failure(result: DebugInfo) -> tuple[str, str] | None:
    # NOTE[GX]: tell the kind too, for the log of the problems (27-dec-2026)
    # [step 1]
    if result.returncode is None:
        return 'timeout', result.stderr
    # [step 2]
    if result.returncode:
        name = _signal_name(result.returncode)
        reason = f"exit status {result.returncode}"
        return ('crash', f"{reason}, {name}") if name else ('exit-status', reason)
    # [step 3]
    if not result.stdout.strip():
        return 'no-output', "empty standard output"
    # [step 4]
    return None
```
