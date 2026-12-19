> This file is part of [**Byron v0.8**](https://pypi.org/project/byron/)\
> Copyright ©️ 2023-26 Giovanni Squillero and Alberto Tonda\
> SPDX-License-Identifier: [Apache-2.0](https://opensource.org/license/apache-2-0/)

# Population.individuals

Property of `Population`, defined in `src/byron/classes/population.py`.

## Overview

The list of the individuals of the population, in their current order (best first after `sort`). It is the internal list, not a copy, so changes to it change the population.

## Pseudocode

```text
return self._individuals  # (1)
```

## Steps

1. Return the internal list.
