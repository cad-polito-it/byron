> This file is part of [**Byron v0.8**](https://pypi.org/project/byron/)\
> Copyright ©️ 2023-26 Giovanni Squillero and Alberto Tonda\
> SPDX-License-Identifier: [Apache-2.0](https://opensource.org/license/apache-2-0/)

# ParallelScriptEvaluator.__str__

Method of `ParallelScriptEvaluator`, defined in `src/byron/classes/evaluator.py`.

## Overview

Describes the evaluator by its class and the name of the phenotype file (not the script), e.g. `ParallelScriptEvaluator❬prog.s❭`.

## Pseudocode

```text
return 'ParallelScriptEvaluator❬' + filename + '❭'  # (1)
```

## Steps

1. Return the class name and the file name.
