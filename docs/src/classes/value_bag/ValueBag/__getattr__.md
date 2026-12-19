> This file is part of [**Byron v0.8**](https://pypi.org/project/byron/)\
> Copyright ©️ 2023-26 Giovanni Squillero and Alberto Tonda\
> SPDX-License-Identifier: [Apache-2.0](https://opensource.org/license/apache-2-0/)

# ValueBag.__getattr__

Method of `ValueBag`, defined in `src/byron/classes/value_bag.py`.

## Overview

Allows reading a safe key as an attribute, e.g. `bag.x` for `bag['x']`; a missing key gives `None`. Python calls it only for names that are not regular attributes, so keys such as `keys` or `items` cannot be read this way.

## Pseudocode

```text
assert key is a str                         # (1)
assert key matches [a-z_][a-z_0-9]*         # (1)
return self[key]                            # (2)
```

## Steps

1. In paranoia mode, check that the name is a string and a safe key.
2. Return the item, or the default of `__missing__`.
