> This file is part of [**Byron v0.8**](https://pypi.org/project/byron/)\
> Copyright ©️ 2023-26 Giovanni Squillero and Alberto Tonda\
> SPDX-License-Identifier: [Apache-2.0](https://opensource.org/license/apache-2-0/)

# integer_parameter

Factory function, defined in `src/byron/framework/parameter.py`.

## Overview

Returns the class of an integer parameter in the half-open range `[min_, max_)`. In paranoia mode, it emits syntax hints for ranges that look like the half-open convention was misunderstood, such as a range of a single value or of `10ⁿ - 1` values. Equal ranges return the same class.

## Pseudocode

```text
assert min_ and max_ are ints               # (1)
assert hints()                              # (2)
return _numeric(type_ = int, min_, max_)    # (3)
```

## Steps

1. In paranoia mode, check that both bounds are integers.
2. In paranoia mode, emit at most one hint: the range holds a single value; the range holds `10ⁿ - 1` values (e.g., `[0, 99)`), so the maximum is one less than probably intended; the range holds `2ⁿ - 1` or `2ⁿ + 1` values. The last hint reports `max_` as the maximum instead of `max_ - 1` (L29).
3. Return the cached numeric class for the range.
