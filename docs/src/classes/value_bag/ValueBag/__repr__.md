> This file is part of [**Byron v0.8**](https://pypi.org/project/byron/)\
> Copyright ©️ 2023-26 Giovanni Squillero and Alberto Tonda\
> SPDX-License-Identifier: [Apache-2.0](https://opensource.org/license/apache-2-0/)

# ValueBag.__repr__

Method of `ValueBag`, defined in `src/byron/classes/value_bag.py`.

## Overview

Represents the bag by its module, its class and its address, e.g. `<byron.classes.value_bag.ValueBag @ 0x10a2b3c40>`, without its content.

## Pseudocode

```text
return '<' + module + '.' + class name + ' @ ' + hex(id(self)) + '>'  # (1)
```

## Steps

1. Return the qualified class name and the hexadecimal address of the object.
