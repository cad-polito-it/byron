> This file is part of [**Byron v0.8**](https://pypi.org/project/byron/)\
> Copyright ©️ 2023-26 Giovanni Squillero and Alberto Tonda\
> SPDX-License-Identifier: [Apache-2.0](https://opensource.org/license/apache-2-0/)

# EvaluatorABC.fitness_calls

Property of `EvaluatorABC`, defined in `src/byron/classes/evaluator.py`.

## Overview

The number of fitness evaluations done so far by this evaluator. The EAs use it for the budget `max_fitness`.

## Pseudocode

```text
return self._fitness_calls  # (1)
```

## Steps

1. Return the counter; it starts at 0 as a class attribute and becomes an instance attribute at the first increment.
