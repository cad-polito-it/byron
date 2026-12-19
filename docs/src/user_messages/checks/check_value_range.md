> This file is part of [**Byron v0.8**](https://pypi.org/project/byron/)\
> Copyright ©️ 2023-26 Giovanni Squillero and Alberto Tonda\
> SPDX-License-Identifier: [Apache-2.0](https://opensource.org/license/apache-2-0/)

# check_value_range

Function, defined in `src/byron/user_messages/checks.py`.

## Overview

Checks that a value lies in the half-open range `[min_, max_)`; either bound may be `None`, meaning no limit. It returns `True` or logs an error and raises `ByronError`.

## Pseudocode

```text
if min_ is not None and val < min_: log error;  raise ByronError(PARANOIA_VALUE_ERROR)   # (1)
if max_ is not None and val ≥ max_: log error;  raise ByronError(PARANOIA_VALUE_ERROR)   # (2)
return True                                                                               # (3)
```

## Steps

1. If a lower bound is given and the value is below it, log `ValueError: val < min_` and raise `ByronError`.
2. If an upper bound is given and the value is equal to or above it, log `ValueError: val >= max_` and raise `ByronError`; the upper bound is excluded.
3. Return `True`.
