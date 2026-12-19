> This file is part of [**Byron v0.8**](https://pypi.org/project/byron/)\
> Copyright ©️ 2023-26 Giovanni Squillero and Alberto Tonda\
> SPDX-License-Identifier: [Apache-2.0](https://opensource.org/license/apache-2-0/)

# FitnessABC.__hash__

Method of `FitnessABC`, defined in `src/byron/classes/fitness.py`.

## Overview

Restores hashing, which defining `__eq__` would otherwise disable, using the hash of the next class in the MRO: the numeric hash for `Integer`, `Float` and `Scalar`, the identity hash for classes without a numeric base (`Vector` defines its own). Note that `Scalar` values that are equal within tolerance may hash differently.

## Pseudocode

```text
return super().__hash__()  # (1)
```

## Steps

1. Return the hash of the next class in the MRO.
