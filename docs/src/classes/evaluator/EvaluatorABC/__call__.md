> This file is part of [**Byron v0.8**](https://pypi.org/project/byron/)\
> Copyright ©️ 2023-26 Giovanni Squillero and Alberto Tonda\
> SPDX-License-Identifier: [Apache-2.0](https://opensource.org/license/apache-2-0/)

# EvaluatorABC.__call__

Method of `EvaluatorABC`, defined in `src/byron/classes/evaluator.py`.

## Overview

Makes an evaluator callable: `evaluator(population)` evaluates the individuals of the population that have no fitness.

## Pseudocode

```text
self.evaluate_population(population)  # (1)
```

## Steps

1. Call `evaluate_population`; nothing is returned.
