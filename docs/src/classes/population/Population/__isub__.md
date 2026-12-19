> This file is part of [**Byron v0.8**](https://pypi.org/project/byron/)\
> Copyright ©️ 2023-26 Giovanni Squillero and Alberto Tonda\
> SPDX-License-Identifier: [Apache-2.0](https://opensource.org/license/apache-2-0/)

# Population.__isub__

Method of `Population`, defined in `src/byron/classes/population.py`.

## Overview

Removes some individuals: `population -= [i1, i2, …]`. Individuals that are not in the population are ignored. Removal uses `list.remove`, which compares with `Individual.__eq__` (an isomorphism test), so it is slow (known bug L5).

## Pseudocode

```text
assert individual is a Sequence of valid Individuals   # (1)
for i in individual:                                   # (2)
    try remove i from self._individuals                # (2)
    on ValueError: skip                                # (2)
return self                                            # (3)
```

## Steps

1. In paranoia mode, check that the argument is a sequence of individuals, and that each is valid, which runs all its node checks.
2. Remove the first individual equal to each one; ignore those not found.
3. Return the population.
