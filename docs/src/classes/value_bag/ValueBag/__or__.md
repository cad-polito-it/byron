> This file is part of [**Byron v0.8**](https://pypi.org/project/byron/)\
> Copyright ©️ 2023-26 Giovanni Squillero and Alberto Tonda\
> SPDX-License-Identifier: [Apache-2.0](https://opensource.org/license/apache-2-0/)

# ValueBag.__or__

Method of `ValueBag`, defined in `src/byron/classes/value_bag.py`.

## Overview

Merges two bags, or a bag and a mapping, into a new bag: `bag | other`. The items of `other` win. From another bag all its items are taken, hidden ones included; from another mapping, those returned by its `items()`.

## Pseudocode

```text
new ← ValueBag(self._items())                          # (1)
if other is a ValueBag: dict.update(new, other._items())  # (2)
else: dict.update(new, other.items())                  # (2)
return new                                             # (3)
```

## Steps

1. Copy all the items of `self` into a new bag.
2. Add the items of `other` with `dict.update`, which bypasses the read-only `__setitem__`.
3. Return the new bag.
