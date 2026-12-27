# _run

| 🖌️ |  |
| --- | --- |
| **Source** | [`classes/evaluator.py`](https://github.com/cad-polito-it/byron/blob/alpha/src/byron/classes/evaluator.py) |
| **Code time** | 24-Dec-2026 12:56:41 |
| **Commit** | [`ff19574`](https://github.com/cad-polito-it/byron/commit/ff19574a683a44e6d08eaf9677da57b21986619f) *style(src): annotate and document the code, and keep the earlier fixes* |
| **Doc time** | 24-Dec-2026 13:35:13 |

## Overview

Runs an external command (no shell) and tells what it did as a [`DebugInfo`](DebugInfo.md). A non-zero exit status or a timeout is reported, never raised: the caller decides what a failed evaluation is worth (see [`_failure`](_failure.md)). Used by [`MakefileEvaluator`](MakefileEvaluator.md), [`PopulationScriptEvaluator`](PopulationScriptEvaluator.md) and [`ParallelScriptEvaluator`](ParallelScriptEvaluator.md).

## Pseudocode

```text
start ← now                                          # [1]
try: run command; keep returncode, stdout, stderr    # [2]
on timeout: returncode ← ∅, stderr ← "timed out"     # [3]
return DebugInfo(command, outputs, cwd, now − start) # [4]
```

## Implementation

```python
def _run(command: Sequence[str], *, cwd: str | None, timeout: int | None) -> DebugInfo:
    # [step 1]
    start = time.perf_counter()
    try:
        # [step 2]
        # no shell, no exception on a non-zero exit status
        result = subprocess.run(
            # NOTE[GX]: UTF-8 whatever the locale (25-dec-2026)
            list(command), cwd=cwd, shell=False, check=False, encoding='utf-8', errors='replace', timeout=timeout, capture_output=True
        )
        returncode, stdout, stderr = result.returncode, result.stdout or '', result.stderr or ''
    except subprocess.TimeoutExpired:
        # [step 3]
        returncode, stdout, stderr = None, '', f"timed out after {timeout} seconds"
    # [step 4]
    return DebugInfo(
        cmdline=' '.join(command),
        stdout=stdout,
        stderr=stderr,
        returncode=returncode,
        cwd=cwd or os.getcwd(),
        elapsed=time.perf_counter() - start,
    )
```
