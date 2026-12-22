# _run

Private function, defined in `src/byron/classes/evaluator.py`.

## Overview

Runs an external command for an evaluator and returns what it did, as a `DebugInfo`: the command line, the standard output and error, the exit status, the directory, and the wall-clock seconds the command took (`elapsed`, timeouts included, added on 21-Dec-2026 for `EvaluatorABC.time_stats`). A non-zero exit status or a timeout is reported, never raised, so that one failing evaluation does not stop the run: the caller decides what it is worth (`_failure`, `EvaluatorABC._fallback`). Added on 17-Dec-2026, with the fix of known bug M6.

## Pseudocode

```text
start ← perf_counter()                                                     # (1)
try:                                                                       # (2)
    r ← subprocess.run(command, cwd, check = False, text, timeout, capture output)  # (2)
    status, out, err ← r.returncode, r.stdout or '', r.stderr or ''       # (2)
on TimeoutExpired:                                                         # (3)
    status, out, err ← None, '', 'timed out after <timeout> seconds'      # (3)
return DebugInfo(join(command, ' '), out, err, status, cwd or os.getcwd(),  # (4)
                 elapsed = perf_counter() - start)                         # (4)
```

## Steps

1. Start the clock (`time.perf_counter`).
2. Run the command without a shell, in `cwd`, capturing its output as text, without raising on a non-zero exit status.
3. On a timeout, report the status as `None`, with no output, and say it in the standard error.
4. Return the record, with the seconds elapsed since step 1, a timeout included; without a `cwd`, the current directory.
