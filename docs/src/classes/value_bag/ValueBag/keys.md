> This file is part of [**Byron v0.8**](https://pypi.org/project/byron/)\
> Copyright ©️ 2023-26 Giovanni Squillero and Alberto Tonda\
> SPDX-License-Identifier: [Apache-2.0](https://opensource.org/license/apache-2-0/)

# ValueBag.keys

Method of `ValueBag`, defined in `src/byron/classes/value_bag.py`.

## Overview

Returns the safe keys only, i.e., those that are valid Python identifiers (`[a-z_][a-z_0-9]*`, ignoring case), hiding the options that start with `$`. It returns a list, not a view. Unpacking with `**` uses it, so only safe keys reach `str.format`.

## Pseudocode

```text
return [k ∈ dict.keys(self) | k matches [a-z_][a-z_0-9]*]  # (1)
```

## Steps

1. Return, as a list, the keys that fully match the safe-key pattern.
