> This file is part of [**Byron v0.8**](https://pypi.org/project/byron/)\
> Copyright ©️ 2023-26 Giovanni Squillero and Alberto Tonda\
> SPDX-License-Identifier: [Apache-2.0](https://opensource.org/license/apache-2-0/)

# ValueBag.__missing__

Method of `ValueBag`, defined in `src/byron/classes/value_bag.py`.

## Overview

Gives a default to missing keys, so that reading a bag never raises `KeyError`: an option (a key starting with `$`) defaults to `False`, anything else to `None`. The default does not apply to `str.format(**bag)`, which receives a plain copy of the safe items: there, an unknown placeholder raises `KeyError`.

## Pseudocode

```text
if key matches \$[a-z_0-9]*: return False  # (1)
return None                                # (2)
```

## Steps

1. If the key is an option name, return `False`.
2. Otherwise return `None`. The key is not added to the bag.
