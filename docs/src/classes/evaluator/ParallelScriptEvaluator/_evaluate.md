> This file is part of [**Byron v0.8**](https://pypi.org/project/byron/)\
> Copyright ©️ 2023-26 Giovanni Squillero and Alberto Tonda\
> SPDX-License-Identifier: [Apache-2.0](https://opensource.org/license/apache-2-0/)

# ParallelScriptEvaluator._evaluate

Private method of `ParallelScriptEvaluator`, defined in `src/byron/classes/evaluator.py`.

## Overview

Evaluates one phenotype: in a new temporary directory, links the required files, writes the phenotype, and runs the script with the flags, the phenotype file name and the required files as arguments. It never raises on a failure, not even on a timeout (since 17-Dec-2026): it returns a `DebugInfo` with the command line, the outputs, the exit status (`None` after a timeout) and the directory, which is already deleted when the caller reads it (L29).

## Pseudocode

```text
with a temporary directory D (prefix 'byron_'):                                    # (1)
    for f in other_required_files: assert f exists;  symlink base_dir/f → D/f      # (2)
    write phenotype to D/filename                                                  # (3)
    return _run([script, *flags, filename, *other_required_files], cwd = D, timeout)  # (4)
```

## Steps

1. Create a temporary directory.
2. In paranoia mode, check that each required file exists, then link it into the temporary directory.
3. Write the phenotype under `filename`.
4. Run the script in the temporary directory with `_run`, and return what it did.
