# DebugInfo

Class.

| | |
| --- | --- |
| Source | `classes/evaluator.py` |
| Code last changed | `64ddda7`, 2026-12-21, version 0.8a2.dev0 (feat(evaluator): add evaluation statistics with a bootstrapped time CI) |
| Page written | 2026-12-24 |


## Overview

A dataclass (keyword-only, slotted) that records what an external command did: the command line, standard output and error, exit status (`None` if it timed out), working directory and wall-clock time. Returned by [`_run`](_run.md); its text goes into the error messages of [`EvaluatorABC._fallback`](EvaluatorABC.md).

## Known bugs

- **L29** (Low): `cwd` names a temporary directory that was already deleted when the information is read.

## Implementation

```python
@dataclass(kw_only=True, slots=True)
class DebugInfo:
    cmdline: str
    stdout: str
    stderr: str
    returncode: int | None  # None if the command timed out
    cwd: str
    elapsed: float = 0.0  # wall-clock seconds of the command
```
