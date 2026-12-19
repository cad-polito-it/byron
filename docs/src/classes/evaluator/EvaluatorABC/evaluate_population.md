> This file is part of [**Byron v0.8**](https://pypi.org/project/byron/)\
> Copyright ©️ 2023-26 Giovanni Squillero and Alberto Tonda\
> SPDX-License-Identifier: [Apache-2.0](https://opensource.org/license/apache-2-0/)

# EvaluatorABC.evaluate_population

Abstract method of `EvaluatorABC`, defined in `src/byron/classes/evaluator.py`.

## Overview

Evaluates the individuals of a population that have no fitness yet, and sets their fitness. Every concrete evaluator implements it; the base implementation raises `NotImplementedError`.

## Pseudocode

```text
raise NotImplementedError  # (1)
```

## Steps

1. Raise `NotImplementedError`.
