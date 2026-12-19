> This file is part of [**Byron v0.8**](https://pypi.org/project/byron/)\
> Copyright ©️ 2023-26 Giovanni Squillero and Alberto Tonda\
> SPDX-License-Identifier: [Apache-2.0](https://opensource.org/license/apache-2-0/)

# Scalar.is_fitter

Method of `Scalar`, defined in `src/byron/fitness/basic.py`.

## Overview

A `Scalar` is fitter than another if they are distinguishable and its value is larger. Values within tolerance are never fitter than each other.

## Pseudocode

```text
assert self.check_comparable(other)                 # (1)
return self ≠ other and float(self) > float(other)  # (2)
```

## Steps

1. In paranoia mode, check that the values are comparable.
2. Return whether they are distinguishable (`!=`, i.e., `is_distinguishable`) and this one is larger.
