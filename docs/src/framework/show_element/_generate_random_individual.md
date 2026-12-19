> This file is part of [**Byron v0.8**](https://pypi.org/project/byron/)\
> Copyright ©️ 2023-26 Giovanni Squillero and Alberto Tonda\
> SPDX-License-Identifier: [Apache-2.0](https://opensource.org/license/apache-2-0/)

# _generate_random_individual

Private function, defined in `src/byron/framework/show_element.py`.

## Overview

Generates one random individual from a frame or macro with a given seed, leaving the global random generator as it was, so that showing an element does not affect a run. A recursive `bnf` deeper than its `depth_limit` makes the initializer retry (see `_recursive_unroll`).

## Pseudocode

```text
saved ← rrandom.state                                       # (1)
rrandom.seed(seed)                                          # (1)
R ← []                                                      # (2)
while R = ∅: R ← random_individual(frame)                   # (2)
rrandom.state ← saved                                       # (3)
return R[0]                                                 # (4)
```

## Steps

1. Save the state of `rrandom` and reseed it.
2. Call the `random_individual` operator until it returns an individual. It is called positionally; the frame is not recorded as a parent, as only individuals are (before 17-Dec-2026 it was, known bug M9). The call also counts in the statistics of the operator.
3. Restore the state of `rrandom`.
4. Return the individual.
