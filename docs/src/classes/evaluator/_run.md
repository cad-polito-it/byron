> This file is part of [**Byron v0.8**](https://pypi.org/project/byron/)\
> Copyright ©️ 2023-26 Giovanni Squillero and Alberto Tonda\
> SPDX-License-Identifier: [Apache-2.0](https://opensource.org/license/apache-2-0/)

# _run

Private function, defined in `src/byron/classes/evaluator.py`.

## Overview

Runs an external command for an evaluator and returns what it did, as a `DebugInfo`: the command line, the standard output and error, the exit status, and the directory. A non-zero exit status or a timeout is reported, never raised, so that one failing evaluation does not stop the run: the caller decides what it is worth (`_failure`, `EvaluatorABC._fallback`). Added on 17-Dec-2026, with the fix of known bug M6.

## Pseudocode

```text
try:                                                                       # (1)
    r ← subprocess.run(command, cwd, check = False, text, timeout, capture output)  # (1)
    status, out, err ← r.returncode, r.stdout or '', r.stderr or ''       # (1)
on TimeoutExpired:                                                         # (2)
    status, out, err ← None, '', 'timed out after <timeout> seconds'      # (2)
return DebugInfo(join(command, ' '), out, err, status, cwd or os.getcwd())  # (3)
```

## Steps

1. Run the command without a shell, in `cwd`, capturing its output as text, without raising on a non-zero exit status.
2. On a timeout, report the status as `None`, with no output, and say it in the standard error.
3. Return the record; without a `cwd`, the current directory.
