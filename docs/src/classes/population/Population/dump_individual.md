> This file is part of [**Byron v0.8**](https://pypi.org/project/byron/)\
> Copyright ©️ 2023-26 Giovanni Squillero and Alberto Tonda\
> SPDX-License-Identifier: [Apache-2.0](https://opensource.org/license/apache-2-0/)

# Population.dump_individual

Method of `Population`, defined in `src/byron/classes/population.py`.

## Overview

Renders an individual of the population, given as an index or as an object, as text, with the population's extra parameters overridden by `extra_parameters`. The canonic representation is dumped, so labels are stable; this clones and relabels the individual at every call (L30). The evaluators call it to get the phenotypes.

## Pseudocode

```text
if ind is an int: ind ← self.individuals[ind]                              # (1)
if extra_parameters is None: extra_parameters ← {}                         # (2)
assert extra_parameters is a dict                                          # (2)
return ind.canonic_representation.dump(population_extra_parameters | extra_parameters)  # (3)
```

## Steps

1. Resolve an index to the individual.
2. Default the extra parameters to an empty dictionary, and check their type in paranoia mode.
3. Dump the canonic representation of the individual with the merged parameters.
