> This file is part of [**Byron v0.8**](https://pypi.org/project/byron/)\
> Copyright ©️ 2023-26 Giovanni Squillero and Alberto Tonda\
> SPDX-License-Identifier: [Apache-2.0](https://opensource.org/license/apache-2-0/)

# SElement.__hash__

Method of `SElement`, defined in `src/byron/classes/selement.py`.

## Overview

Hashes a syntactic element instance by its identity, consistently with `__eq__`. A `todo` in the code wonders whether it should hash `self` instead.

## Pseudocode

```text
return id(self)  # (1)
```

## Steps

1. Return the memory address of the object.
