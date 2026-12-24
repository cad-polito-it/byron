# _failure

| 🖌️ |  |
| --- | --- |
| **Source** | [`classes/evaluator.py`](https://github.com/cad-polito-it/byron/blob/alpha/src/byron/classes/evaluator.py) |
| **Code time** | 17-Dec-2026 19:54:59 |
| **Commit** | [`6a2f294`](https://github.com/cad-polito-it/byron/commit/6a2f29454219c2bb6341560d87148849f2bcde81) *feat!: add frame_parameter, one counter for all the ids, fix H1-H4 and more* |
| **Doc time** | 24-Dec-2026 10:08:27 |

## Overview

Tells why an external evaluation failed, or returns `None` if it did not: a timeout (its message), a non-zero exit status, or an empty standard output. Used by the script and makefile evaluators.

## Pseudocode

```text
if returncode = ∅: return stderr                  # [1]
if returncode ≠ 0: return "exit status n"        # [2]
if stdout is blank: return "empty standard output"  # [3]
return ∅                                          # [4]
```

## Implementation

```python
def _failure(result: DebugInfo) -> str | None:
    # [step 1]
    # timeout
    if result.returncode is None:
        return result.stderr
    # [step 2]
    if result.returncode:
        return f"exit status {result.returncode}"
    # [step 3]
    if not result.stdout.strip():
        return "empty standard output"
    # [step 4]
    return None
```
