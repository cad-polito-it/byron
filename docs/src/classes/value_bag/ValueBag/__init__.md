> This file is part of [**Byron v0.8**](https://pypi.org/project/byron/)\
> Copyright ©️ 2023-26 Giovanni Squillero and Alberto Tonda\
> SPDX-License-Identifier: [Apache-2.0](https://opensource.org/license/apache-2-0/)

# ValueBag.__init__

Method of `ValueBag`, defined in `src/byron/classes/value_bag.py`.

## Overview

Creates a read-only dictionary of parameters and options, used to render macros. It accepts what `dict` accepts (a mapping or an iterable of pairs, plus keyword arguments); from another `ValueBag` it copies all the keys, including the hidden ones.

## Pseudocode

```text
if init is a ValueBag: dict.__init__(self, init._items(), **items)  # (1)
else if init: dict.__init__(self, init, **items)                    # (2)
else: dict.__init__(self, **items)                                  # (3)
```

## Steps

1. From another `ValueBag`, copy all its items, hidden keys (such as `$` options) included; the plain `items()` would only return the safe keys.
2. From any other non-empty `init`, initialize as a `dict`.
3. Otherwise, use only the keyword arguments.
