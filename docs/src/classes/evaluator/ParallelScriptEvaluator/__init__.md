> This file is part of [**Byron v0.8**](https://pypi.org/project/byron/)\
> Copyright ©️ 2023-26 Giovanni Squillero and Alberto Tonda\
> SPDX-License-Identifier: [Apache-2.0](https://opensource.org/license/apache-2-0/)

# ParallelScriptEvaluator.__init__

Method of `ParallelScriptEvaluator`, defined in `src/byron/classes/evaluator.py`.

## Overview

Creates an evaluator that runs a script once per individual, in parallel threads, each in its own temporary directory with the phenotype and the other required files. `default_result` is the output used when the script fails; if it is empty, a failure stops the run. The class docstring was copied from `MakefileEvaluator` (known bug L15).

## Pseudocode

```text
EvaluatorABC.__init__(self, **kwargs)                                         # (1)
store script, filename, flags, other_required_files, timeout, default_result  # (2)
base_dir ← os.getcwd()                                                        # (2)
```

## Steps

1. Initialize the common options.
2. Store the configuration (flags and files as tuples) and the current directory, from which the required files are linked.
