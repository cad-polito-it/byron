> This file is part of [**Byron v0.8**](https://pypi.org/project/byron/)\
> Copyright ©️ 2023-26 Giovanni Squillero and Alberto Tonda\
> SPDX-License-Identifier: [Apache-2.0](https://opensource.org/license/apache-2-0/)

# ValueBag.items

Method of `ValueBag`, defined in `src/byron/classes/value_bag.py`.

## Overview

Returns the `(key, value)` pairs of the safe keys only, as a list.

## Pseudocode

```text
return [(k, v) for (k, v) in dict.items(self) if k matches [a-z_][a-z_0-9]*]  # (1)
```

## Steps

1. Return, as a list, the pairs whose key fully matches the safe-key pattern.
