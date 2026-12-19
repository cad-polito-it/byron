> This file is part of [**Byron v0.8**](https://pypi.org/project/byron/)\
> Copyright ©️ 2023-26 Giovanni Squillero and Alberto Tonda\
> SPDX-License-Identifier: [Apache-2.0](https://opensource.org/license/apache-2-0/)

# ParameterABC.value

Property of `ParameterABC`, with a setter, defined in `src/byron/classes/parameter.py`.

## Overview

The value of the parameter, `None` until it is initialized. Assigning a value checks it, in paranoia mode, with `is_correct`, which each concrete parameter class defines.

## Pseudocode

```text
get:
    return self._value                       # (1)
set(new_value):
    assert self.is_correct(new_value)        # (2)
    self._value ← new_value                  # (2)
```

## Steps

1. The getter returns `_value`.
2. The setter checks the new value in paranoia mode (`AssertionError` if it is invalid) and stores it. Code that writes `_value` directly, such as `parameter_uniform_crossover`, skips the check (known bug M4).
