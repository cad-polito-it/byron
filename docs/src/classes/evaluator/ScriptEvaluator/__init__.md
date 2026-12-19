> This file is part of [**Byron v0.8**](https://pypi.org/project/byron/)\
> Copyright ©️ 2023-26 Giovanni Squillero and Alberto Tonda\
> SPDX-License-Identifier: [Apache-2.0](https://opensource.org/license/apache-2-0/)

# ScriptEvaluator.__init__

Method of `ScriptEvaluator`, defined in `src/byron/classes/evaluator.py`.

## Overview

Creates an evaluator that writes the phenotypes of all the individuals to evaluate into files in the current directory, then calls one script with all the file names, and reads one line of results per file. `args` are passed to the script before the file names; `filename_format` builds the file names from the individual ids. `default_result` is the output of every individual when the evaluation fails (see `EvaluatorABC._fallback`); the default, `''`, makes a failure raise.

## Pseudocode

```text
EvaluatorABC.__init__(self, **kwargs)                               # (1)
self._script_name ← script_name                                     # (2)
self._script_options ← args or []                                   # (2)
self._file_name ← filename_format;  self._timeout ← timeout         # (2)
self._default_result ← default_result                               # (2)
```

## Steps

1. Initialize the common options; `max_workers` has no effect on this evaluator.
2. Store the script, its arguments (an empty list if none), the file name format (default `phenotype_{i:x}.txt`, the id in hexadecimal) the timeout, and the default result.
