> This file is part of [**Byron v0.8**](https://pypi.org/project/byron/)\
> Copyright ©️ 2023-26 Giovanni Squillero and Alberto Tonda\
> SPDX-License-Identifier: [Apache-2.0](https://opensource.org/license/apache-2-0/)

# Population.update_extra_parameters

Method of `Population`, defined in `src/byron/classes/population.py`.

## Overview

Sets some extra parameters of the population, used to dump its individuals, over the current ones; the others keep their values, e.g., those loaded from a checkpoint. `simple_ea` calls it when it resumes a run, or starts from a given population, with its `population_extra_parameters`. Added on 18-Dec-2026, for known bug L34.

## Pseudocode

```text
assert extra_parameters is a dict                         # (1)
self._population_extra_parameters |= extra_parameters     # (2)
```

## Steps

1. In paranoia mode, check that the argument is a dictionary.
2. Merge it into the extra parameters of the population: the given values win.
