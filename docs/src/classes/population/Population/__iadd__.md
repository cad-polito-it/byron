> This file is part of [**Byron v0.8**](https://pypi.org/project/byron/)\
> Copyright ©️ 2023-26 Giovanni Squillero and Alberto Tonda\
> SPDX-License-Identifier: [Apache-2.0](https://opensource.org/license/apache-2-0/)

# Population.__iadd__

Method of `Population`, defined in `src/byron/classes/population.py`.

## Overview

Adds a batch of new individuals: `population += [i1, i2, …]`. Each batch starts a new generation: the generation counter is incremented, and the new individuals are born in it with apparent age 0.

## Pseudocode

```text
assert individual is a Sequence of Individuals                    # (1)
assert all i.run_paranoia_checks()                                # (1)
self._check_signatures(individual)                                # (2)
self._generation += 1                                             # (3)
for i in individual:                                              # (4)
    i.age.birth ← generation;  i.age.apparent_age ← 0             # (4)
    append i                                                      # (4)
if memory is kept: memory |= set(individual)                      # (5)
return self                                                       # (6)
```

## Steps

1. In paranoia mode, check that the argument is a sequence of individuals and run their paranoia checks.
2. Warn if some of them come from a different grammar.
3. Increment the generation, even for an empty batch.
4. Set the birth of each individual to the new generation, reset its apparent age, and append it.
5. If the population keeps a memory, add the individuals to it.
6. Return the population, as in-place operators must.
