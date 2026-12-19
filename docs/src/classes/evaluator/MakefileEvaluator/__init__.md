> This file is part of [**Byron v0.8**](https://pypi.org/project/byron/)\
> Copyright ©️ 2023-26 Giovanni Squillero and Alberto Tonda\
> SPDX-License-Identifier: [Apache-2.0](https://opensource.org/license/apache-2-0/)

# MakefileEvaluator.__init__

Method of `MakefileEvaluator`, defined in `src/byron/classes/evaluator.py`.

## Overview

Creates an evaluator that builds and runs each phenotype with `make`, in a temporary directory, and reads the fitness from the standard output. `filename` is the name of the phenotype file, normally a prerequisite of the Makefile; `required_files` are linked into the directory along with the Makefile. Missing required files are built once, here, with `make` in the current directory. `default_result` is the output used for an evaluation that fails (see `EvaluatorABC._fallback`); the default, `''`, makes a failure raise.

## Pseudocode

```text
EvaluatorABC.__init__(self, **kwargs)                                     # (1)
store filename, make_command, make_flags, makefile, required_files,       # (2)
      timeout, stdout_cleaner, default_result;  base_dir ← os.getcwd()    # (2)
for f in required_files:                                                  # (3)
    if f does not exist: run [make_command, *make_flags, f], check = True # (3)
```

## Steps

1. Initialize the common options.
2. Store the configuration; flags and required files become tuples. The current directory is recorded, because the files are linked from there.
3. Build each missing required file with `make`, with the same flags and timeout; a failure raises `CalledProcessError` from the constructor.
