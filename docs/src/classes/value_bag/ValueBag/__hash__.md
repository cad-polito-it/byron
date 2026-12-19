> This file is part of [**Byron v0.8**](https://pypi.org/project/byron/)\
> Copyright ©️ 2023-26 Giovanni Squillero and Alberto Tonda\
> SPDX-License-Identifier: [Apache-2.0](https://opensource.org/license/apache-2-0/)

# ValueBag.__hash__

Method of `ValueBag`, defined in `src/byron/classes/value_bag.py`.

## Overview

Makes a bag hashable, from its safe items only, so two bags that differ only in their hidden keys have the same hash. It is marked `todo`. It raises `TypeError` if a value is not hashable.

## Pseudocode

```text
return hash(tuple(sorted(self.items())))  # (1)
```

## Steps

1. Sort the safe `(key, value)` pairs and hash them as a tuple. Pairs with the same key cannot occur, so the values are never compared by the sort.
