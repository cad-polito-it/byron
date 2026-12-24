# _failure

Function.

| | |
| --- | --- |
| Source | `classes/evaluator.py` |
| Code last changed | `6a2f294`, 2026-12-17, version 0.8a1.dev68 (feat!: add frame_parameter, one counter for all the ids, fix H1-H4 and more) |
| Page written | 2026-12-24 |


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
