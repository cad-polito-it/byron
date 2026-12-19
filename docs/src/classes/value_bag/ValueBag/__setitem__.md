> This file is part of [**Byron v0.8**](https://pypi.org/project/byron/)\
> Copyright ©️ 2023-26 Giovanni Squillero and Alberto Tonda\
> SPDX-License-Identifier: [Apache-2.0](https://opensource.org/license/apache-2-0/)

# ValueBag.__setitem__

Method of `ValueBag`, defined in `src/byron/classes/value_bag.py`.

## Overview

Makes `bag[key] = value` fail: a bag is read-only. `dict.update` and `|=` bypass it, though (see `__ior__`).

## Pseudocode

```text
raise NotImplementedError  # (1)
```

## Steps

1. Raise `NotImplementedError` with the key and the value.
