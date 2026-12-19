> This file is part of [**Byron v0.8**](https://pypi.org/project/byron/)\
> Copyright ©️ 2023-26 Giovanni Squillero and Alberto Tonda\
> SPDX-License-Identifier: [Apache-2.0](https://opensource.org/license/apache-2-0/)

# ValueBag.__ior__

Method of `ValueBag`, defined in `src/byron/classes/value_bag.py`.

## Overview

Merges another bag, or a mapping, into this bag in place: `bag |= other`. Despite the bag being read-only, this modifies it, because `dict.update` bypasses `__setitem__`.

## Pseudocode

```text
if other is a ValueBag: dict.update(self, other._items())  # (1)
else: dict.update(self, other.items())                     # (1)
return self                                                # (2)
```

## Steps

1. Add, overwriting, all the items of another bag (hidden ones included) or the items of a mapping.
2. Return the same bag.
