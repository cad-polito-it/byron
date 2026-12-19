> This file is part of [**Byron v0.8**](https://pypi.org/project/byron/)\
> Copyright ©️ 2023-26 Giovanni Squillero and Alberto Tonda\
> SPDX-License-Identifier: [Apache-2.0](https://opensource.org/license/apache-2-0/)

# counter_parameter

Factory function decorated with `@functools.cache`, defined in `src/byron/framework/parameter.py`.

## Overview

Returns the class of a counter: each mutation of any instance sets its value to the next number of a counter shared by all the instances, starting from 1. Any value is correct. Since the function is cached, every call returns the same class, and thus the same counter. It is not listed in the module's `__all__`.

## Pseudocode

```text
class T(ParameterABC):                                  # (1)
    COUNTER ← 0                                         # (1)
    is_correct(obj): return True                        # (2)
    mutate(s): T.COUNTER += 1;  value ← T.COUNTER       # (3)
name T 'Counter[]'                                      # (4)
return T                                                # (4)
```

## Steps

1. Create a subclass of `ParameterABC` with a class-wide counter at 0.
2. Accept any value.
3. On every mutation, whatever the strength, increment the class counter and use it as the value. The counter is not saved in checkpoints.
4. Name the class `Counter[]` and return it.
