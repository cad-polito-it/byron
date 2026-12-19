> This file is part of [**Byron v0.8**](https://pypi.org/project/byron/)\
> Copyright ©️ 2023-26 Giovanni Squillero and Alberto Tonda\
> SPDX-License-Identifier: [Apache-2.0](https://opensource.org/license/apache-2-0/)

# Vector.__mul__

Method of `Vector`, defined in `src/byron/fitness/basic.py`.

## Overview

Multiplies every element of the vector by a number. It is used by the `Estimator` to compute a target scaled by the temperature. Despite the annotation, it returns a plain `list`, not a `Vector` (known bug L10).

## Pseudocode

```text
assert other is an int or a float          # (1)
return [v · other for v in self._values]   # (2)
```

## Steps

1. Check that the factor is a number; the check is an `assert`.
2. Return the list of the products; each element's multiplication returns a plain number, not a fitness.
