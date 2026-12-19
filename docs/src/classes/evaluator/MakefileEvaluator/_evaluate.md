> This file is part of [**Byron v0.8**](https://pypi.org/project/byron/)\
> Copyright ©️ 2023-26 Giovanni Squillero and Alberto Tonda\
> SPDX-License-Identifier: [Apache-2.0](https://opensource.org/license/apache-2-0/)

# MakefileEvaluator._evaluate

Private method of `MakefileEvaluator`, defined in `src/byron/classes/evaluator.py`.

## Overview

Evaluates one phenotype: in a new temporary directory, links the Makefile and the required files, writes the phenotype, runs `make`, and returns what the run did, as a `DebugInfo`. A failure, such as a non-zero exit status or a timeout, is reported, not raised: `evaluate_population` decides what it is worth. Before 17-Dec-2026 a failure raised and stopped the run (known bug M6).

## Pseudocode

```text
with a temporary directory D (prefix 'byron_'):                              # (1)
    for f in [makefile, *required_files]:                                    # (2)
        assert f exists                                                      # (2)
        symlink base_dir/f → D/f                                             # (2)
    write phenotype to D/filename                                            # (3)
    return _run([make_command, *make_flags], cwd = D, timeout)               # (4)
```

## Steps

1. Create a temporary directory, removed at the end even if cleanup errors occur.
2. In paranoia mode, check that each file exists in the current directory, then link it into the temporary one from the base directory recorded at creation. Symbolic links may need extra permissions on Windows.
3. Write the phenotype under `filename`.
4. Run `make` with its flags in the temporary directory with `_run`, and return its `DebugInfo`. The directory named in it is already deleted when the caller reads it.
