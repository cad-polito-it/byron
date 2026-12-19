> This file is part of [**Byron v0.8**](https://pypi.org/project/byron/)\
> Copyright ©️ 2023-26 Giovanni Squillero and Alberto Tonda\
> SPDX-License-Identifier: [Apache-2.0](https://opensource.org/license/apache-2-0/)

# Population.evaluate

Method of `Population`, defined in `src/byron/classes/population.py`.

## Overview

Not implemented: it raises `NotImplementedError` at once. The code after the `raise`, unreachable, shows the intended behavior: dump all the individuals, evaluate them with an evaluator stored in the population, and set their fitness. Evaluation is done by the evaluators (`EvaluatorABC.__call__`).

## Pseudocode

```text
raise NotImplementedError  # (1)
```

## Steps

1. Raise `NotImplementedError`.
