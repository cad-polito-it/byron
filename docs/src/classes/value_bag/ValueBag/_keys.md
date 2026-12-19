> This file is part of [**Byron v0.8**](https://pypi.org/project/byron/)\
> Copyright ©️ 2023-26 Giovanni Squillero and Alberto Tonda\
> SPDX-License-Identifier: [Apache-2.0](https://opensource.org/license/apache-2-0/)

# ValueBag._keys

Private method of `ValueBag`, defined in `src/byron/classes/value_bag.py`.

## Overview

Returns all the keys, hidden ones included, as the view of the underlying `dict`.

## Pseudocode

```text
return dict.keys(self)  # (1)
```

## Steps

1. Return the keys view of the underlying dictionary.
