> This file is part of [**Byron v0.8**](https://pypi.org/project/byron/)\
> Copyright ©️ 2023-26 Giovanni Squillero and Alberto Tonda\
> SPDX-License-Identifier: [Apache-2.0](https://opensource.org/license/apache-2-0/)

# FitnessABC.check_comparable

Method of `FitnessABC`, defined in `src/byron/classes/fitness.py`.

## Overview

Checks that another fitness can be compared with this one: by default, they must be of exactly the same class. It returns `True`, so that it can be used inside `assert`; it is called only in paranoia mode. Subclasses add their own checks. Comparing values of different classes, e.g., e.g. an `Integer` with a `Scalar`, fails here; `simple_ea` converts its target with `fitness_like` to avoid it (known bug M2, fixed on 17-Dec-2026).

## Pseudocode

```text
assert class(self) = class(other)  # (1)
return True                        # (2)
```

## Steps

1. Raise `AssertionError` if the classes differ. Classes are compared with `==`.
2. Return `True`.
