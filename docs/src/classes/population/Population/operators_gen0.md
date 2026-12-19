> This file is part of [**Byron v0.8**](https://pypi.org/project/byron/)\
> Copyright ©️ 2023-26 Giovanni Squillero and Alberto Tonda\
> SPDX-License-Identifier: [Apache-2.0](https://opensource.org/license/apache-2-0/)

# Population.operators_gen0

Property of `Population`, with a setter, defined in `src/byron/classes/population.py`.

## Overview

The initializers used to create the first generation, set by the EAs. Reading it before it was set raises `AttributeError`.

## Pseudocode

```text
get:
    return self._operators_gen0          # (1)
set(value):
    assert value is not empty            # (2)
    self._operators_gen0 ← list(value)   # (2)
```

## Steps

1. The getter returns the stored list itself.
2. The setter checks, in paranoia mode, that at least one initializer is given, and stores a copy as a list.
