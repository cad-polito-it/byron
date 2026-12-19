> This file is part of [**Byron v0.8**](https://pypi.org/project/byron/)\
> Copyright ©️ 2023-26 Giovanni Squillero and Alberto Tonda\
> SPDX-License-Identifier: [Apache-2.0](https://opensource.org/license/apache-2-0/)

# MakefileEvaluator.__str__

Method of `MakefileEvaluator`, defined in `src/byron/classes/evaluator.py`.

## Overview

Describes the evaluator by its class and the name of the phenotype file, e.g. `MakefileEvaluator❬prog.c❭`.

## Pseudocode

```text
return 'MakefileEvaluator❬' + filename + '❭'  # (1)
```

## Steps

1. Return the class name and the file name.
