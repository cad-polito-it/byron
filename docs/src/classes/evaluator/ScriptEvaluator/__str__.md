> This file is part of [**Byron v0.8**](https://pypi.org/project/byron/)\
> Copyright ©️ 2023-26 Giovanni Squillero and Alberto Tonda\
> SPDX-License-Identifier: [Apache-2.0](https://opensource.org/license/apache-2-0/)

# ScriptEvaluator.__str__

Method of `ScriptEvaluator`, defined in `src/byron/classes/evaluator.py`.

## Overview

Describes the evaluator by its class and its script, e.g. `ScriptEvaluator❬./fitness.sh❭`.

## Pseudocode

```text
return 'ScriptEvaluator❬' + script_name + '❭'  # (1)
```

## Steps

1. Return the class name and the script name.
