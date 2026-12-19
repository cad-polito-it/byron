> This file is part of [**Byron v0.8**](https://pypi.org/project/byron/)\
> Copyright ©️ 2023-26 Giovanni Squillero and Alberto Tonda\
> SPDX-License-Identifier: [Apache-2.0](https://opensource.org/license/apache-2-0/)

# FitnessABC.is_fitter

Abstract method of `FitnessABC`, defined in `src/byron/classes/fitness.py`.

## Overview

Tells whether this fitness is better than another one; `>` and `<` are based on it. Subclasses must define it, but the base implementation is usable: it compares with the `>` of the next class in the method resolution order, i.e., numeric comparison for `Integer` and `Float`, which mix `FitnessABC` with `int` or `float` and do not override it. (Their instances can be created despite the abstract method because `int.__new__` and `float.__new__` do not check abstract methods.) The result may be randomized; `is_dominant` must be stable.

## Pseudocode

```text
assert self.check_comparable(other)  # (1)
return super().__gt__(other)          # (2)
```

## Steps

1. In paranoia mode, check that the two values are of the same fitness class.
2. Return the result of `__gt__` of the next class after `FitnessABC` in the MRO of the instance, e.g., `int.__gt__`.
