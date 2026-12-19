> This file is part of [**Byron v0.8**](https://pypi.org/project/byron/)\
> Copyright ©️ 2023-26 Giovanni Squillero and Alberto Tonda\
> SPDX-License-Identifier: [Apache-2.0](https://opensource.org/license/apache-2-0/)

# Population.finalized_individuals

Property of `Population`, defined in `src/byron/classes/population.py`.

## Overview

The `(index, individual)` pairs of the individuals that already have a fitness.

## Pseudocode

```text
return tuple((k, i) for (k, i) in enumerate(individuals) if i.finalized)  # (1)
```

## Steps

1. Return, as a tuple, the indexed individuals with a fitness.
