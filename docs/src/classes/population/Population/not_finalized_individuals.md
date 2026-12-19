> This file is part of [**Byron v0.8**](https://pypi.org/project/byron/)\
> Copyright ©️ 2023-26 Giovanni Squillero and Alberto Tonda\
> SPDX-License-Identifier: [Apache-2.0](https://opensource.org/license/apache-2-0/)

# Population.not_finalized_individuals

Property of `Population`, defined in `src/byron/classes/population.py`.

## Overview

The `(index, individual)` pairs of the individuals that have not been evaluated yet, i.e., that have no fitness. The evaluators use it to evaluate only the new individuals.

## Pseudocode

```text
return tuple((k, i) for (k, i) in enumerate(individuals) if not i.finalized)  # (1)
```

## Steps

1. Return, as a tuple, the indexed individuals without a fitness.
