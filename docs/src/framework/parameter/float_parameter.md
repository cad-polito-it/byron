> This file is part of [**Byron v0.8**](https://pypi.org/project/byron/)\
> Copyright ©️ 2023-26 Giovanni Squillero and Alberto Tonda\
> SPDX-License-Identifier: [Apache-2.0](https://opensource.org/license/apache-2-0/)

# float_parameter

Factory function, defined in `src/byron/framework/parameter.py`.

## Overview

Returns the class of a floating-point parameter in the half-open range `[min_, max_)`. Equal ranges return the same class.

## Pseudocode

```text
assert min_ and max_ are Numbers                                # (1)
return _numeric(type_ = float, min_ = float(min_), max_ = float(max_))  # (2)
```

## Steps

1. In paranoia mode, check that both bounds are numbers.
2. Convert them to `float` and return the cached numeric class.
