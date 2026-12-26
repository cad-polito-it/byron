# DebugInfo

| 🖌️ |  |
| --- | --- |
| **Source** | [`classes/evaluator.py`](https://github.com/cad-polito-it/byron/blob/alpha/src/byron/classes/evaluator.py) |
| **Code time** | 24-Dec-2026 12:56:41 |
| **Commit** | [`ff19574`](https://github.com/cad-polito-it/byron/commit/ff19574a683a44e6d08eaf9677da57b21986619f) *style(src): annotate and document the code, and keep the earlier fixes* |
| **Doc time** | 24-Dec-2026 13:35:13 |

## Overview

A dataclass (keyword-only, slotted) that records what an external command did: the command line, standard output and error, exit status (`None` if it timed out), working directory and wall-clock time. Returned by [`_run`](_run.md); its text goes into the error messages of [`EvaluatorABC._fallback`](EvaluatorABC.md). For the evaluators that run each individual in a temporary directory ([`MakefileEvaluator`](MakefileEvaluator.md) and [`ParallelScriptEvaluator`](ParallelScriptEvaluator.md)), the working directory no longer exists when the command is over.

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
