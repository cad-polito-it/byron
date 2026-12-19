> This file is part of [**Byron v0.8**](https://pypi.org/project/byron/)\
> Copyright ©️ 2023-26 Giovanni Squillero and Alberto Tonda\
> SPDX-License-Identifier: [Apache-2.0](https://opensource.org/license/apache-2-0/)

# FitnessABC.is_distinguishable

Method of `FitnessABC`, defined in `src/byron/classes/fitness.py`.

## Overview

Tells whether the difference from another fitness is perceivable; `==` and `!=` are based on it. The default uses the `!=` of the next class in the MRO (e.g., exact numeric inequality); `Scalar` redefines it with a tolerance.

## Pseudocode

```text
assert self.check_comparable(other)  # (1)
return super().__ne__(other)          # (2)
```

## Steps

1. In paranoia mode, check that the two values are of the same fitness class.
2. Return the `__ne__` of the next class in the MRO.
