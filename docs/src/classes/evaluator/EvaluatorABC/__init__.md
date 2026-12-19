> This file is part of [**Byron v0.8**](https://pypi.org/project/byron/)\
> Copyright ©️ 2023-26 Giovanni Squillero and Alberto Tonda\
> SPDX-License-Identifier: [Apache-2.0](https://opensource.org/license/apache-2-0/)

# EvaluatorABC.__init__

Method of `EvaluatorABC`, defined in `src/byron/classes/evaluator.py`.

## Overview

Sets the two options common to all evaluators: `strip_phenotypes`, to turn each phenotype into a compact text before evaluating it, and `max_workers`, the maximum number of concurrent workers (`None` for a reasonable number chosen by the backend). The evaluators get the phenotype of an individual as `self.cook(population.dump_individual(k))`, the dump with the parameters of the population. With `strip_phenotypes`, `cook` is `strip_phenotypes`, which drops the header, if the dump has it, strips the lines and drops the empty ones; without it, the dump is used as it is.

## Pseudocode

```text
if strip_phenotypes: self.cook ← strip_phenotypes   # (1)
else: self.cook ← identity                          # (2)
assert max_workers is None or max_workers ≥ 1       # (3)
self._max_workers ← max_workers                     # (3)
```

## Steps

1. With `strip_phenotypes`, compact each dump with `strip_phenotypes`.
2. Otherwise, use the dump as it is.
3. In paranoia mode, check that `max_workers` is at least 1, and store it.
