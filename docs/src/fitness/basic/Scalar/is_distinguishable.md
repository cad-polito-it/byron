> This file is part of [**Byron v0.8**](https://pypi.org/project/byron/)\
> Copyright ©️ 2023-26 Giovanni Squillero and Alberto Tonda\
> SPDX-License-Identifier: [Apache-2.0](https://opensource.org/license/apache-2-0/)

# Scalar.is_distinguishable

Method of `Scalar`, defined in `src/byron/fitness/basic.py`.

## Overview

Two `Scalar` values are distinguishable if they are not close according to `math.isclose` with the tolerances of this value.

## Pseudocode

```text
assert self.check_comparable(other)                                           # (1)
return not isclose(float(self), float(other), rel_tol, abs_tol)               # (2)
```

## Steps

1. In paranoia mode, check that the other value is a `Scalar` with the same tolerances.
2. Return whether the values are not close.
