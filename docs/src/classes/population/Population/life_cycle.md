> This file is part of [**Byron v0.8**](https://pypi.org/project/byron/)\
> Copyright ©️ 2023-26 Giovanni Squillero and Alberto Tonda\
> SPDX-License-Identifier: [Apache-2.0](https://opensource.org/license/apache-2-0/)

# Population.life_cycle

Method of `Population`, defined in `src/byron/classes/population.py`.

## Overview

Ages the population by `step` and removes the individuals older than `lifespan`, sparing the first `num_heroes`. The EAs call it after creating the offspring but before evaluating them, so some offspring are evaluated after their parents are gone; the fitness setter skips them.

## Pseudocode

```text
self.aging(step, num_heroes)                          # (1)
self −= self.get_elders(lifespan, num_heroes)         # (2)
```

## Steps

1. Age every individual except the first `num_heroes`.
2. Remove those whose apparent age now exceeds `lifespan`.
