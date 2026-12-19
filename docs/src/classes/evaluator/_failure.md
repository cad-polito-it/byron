> This file is part of [**Byron v0.8**](https://pypi.org/project/byron/)\
> Copyright ©️ 2023-26 Giovanni Squillero and Alberto Tonda\
> SPDX-License-Identifier: [Apache-2.0](https://opensource.org/license/apache-2-0/)

# _failure

Private function, defined in `src/byron/classes/evaluator.py`.

## Overview

Tells why an external evaluation failed, or returns `None` if it did not. A run that timed out, ended with a non-zero exit status, or wrote nothing on its standard output is a failure. Added on 17-Dec-2026, with the fix of known bug M6.

## Pseudocode

```text
if r.returncode is None: return r.stderr                                   # (1)
if r.returncode ≠ 0: return 'exit status <returncode>'                     # (2)
if r.stdout holds only white space: return 'empty standard output'         # (3)
return None                                                                # (4)
```

## Steps

1. A status of `None` means a timeout; `_run` described it in the standard error.
2. A non-zero exit status is a failure.
3. So is an empty output, which would give no fitness.
4. Otherwise the run succeeded.
