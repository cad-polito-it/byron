> This file is part of [**Byron v0.8**](https://pypi.org/project/byron/)\
> Copyright ©️ 2023-26 Giovanni Squillero and Alberto Tonda\
> SPDX-License-Identifier: [Apache-2.0](https://opensource.org/license/apache-2-0/)

# FitnessABC._decorate

Private method of `FitnessABC`, defined in `src/byron/classes/fitness.py`.

## Overview

Returns the fitness value as a nice string, without the final `Ƒ` added by `__str__`. The default uses the `__str__` of the next class in the MRO; subclasses override it.

## Pseudocode

```text
return super().__str__()  # (1)
```

## Steps

1. Return the string of the value according to the next class in the MRO (e.g., `int`).
