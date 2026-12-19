> This file is part of [**Byron v0.8**](https://pypi.org/project/byron/)\
> Copyright ©️ 2023-26 Giovanni Squillero and Alberto Tonda\
> SPDX-License-Identifier: [Apache-2.0](https://opensource.org/license/apache-2-0/)

# Individual.age

Property of `Individual`, with a setter, defined in `src/byron/classes/individual.py`.

## Overview

The age of the individual, an `Age` object with the generation of birth and the apparent age. The population sets the birth when the individual is added and increases the apparent age at each generation.

## Pseudocode

```text
get:
    return self._age            # (1)
set(value):
    assert value is not None    # (2)
    self._age ← value           # (2)
```

## Steps

1. The getter returns the `Age` object itself, so `ind.age += 1` calls `Age.__iadd__` on it and then the setter with the same object.
2. The setter checks, in paranoia mode, that the value is not `None`, and stores it.
