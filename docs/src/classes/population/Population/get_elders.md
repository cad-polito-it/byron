> This file is part of [**Byron v0.8**](https://pypi.org/project/byron/)\
> Copyright ©️ 2023-26 Giovanni Squillero and Alberto Tonda\
> SPDX-License-Identifier: [Apache-2.0](https://opensource.org/license/apache-2-0/)

# Population.get_elders

Method of `Population`, defined in `src/byron/classes/population.py`.

## Overview

Returns the individuals whose apparent age exceeds `lifespan`, excluding the first `num_heroes`, which never die of old age.

## Pseudocode

```text
return [i ∈ self._individuals[num_heroes:] | i.age.apparent_age > lifespan]  # (1)
```

## Steps

1. Return, from position `num_heroes` on (all with `None`), the individuals older than `lifespan`.
