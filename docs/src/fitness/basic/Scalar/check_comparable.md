> This file is part of [**Byron v0.8**](https://pypi.org/project/byron/)\
> Copyright ©️ 2023-26 Giovanni Squillero and Alberto Tonda\
> SPDX-License-Identifier: [Apache-2.0](https://opensource.org/license/apache-2-0/)

# Scalar.check_comparable

Method of `Scalar`, defined in `src/byron/fitness/basic.py`.

## Overview

Checks that another value can be compared with this `Scalar`: same class, and the same absolute and relative tolerances. Values built by `make_fitness` (default tolerances) cannot be compared with values with custom tolerances; `fitness_like` builds values with the tolerances of a sample.

## Pseudocode

```text
assert FitnessABC.check_comparable(self, other)                          # (1)
assert other is not a Scalar or the abs_tol are equal                    # (2)
assert other is not a Scalar or the rel_tol are equal                    # (2)
return True                                                              # (3)
```

## Steps

1. Check that the classes are the same.
2. Check that the tolerances are the same; the messages show both values with their tolerances.
3. Return `True`.
