> This file is part of [**Byron v0.8**](https://pypi.org/project/byron/)\
> Copyright ©️ 2023-26 Giovanni Squillero and Alberto Tonda\
> SPDX-License-Identifier: [Apache-2.0](https://opensource.org/license/apache-2-0/)

# ParameterABC.__eq__

Method of `ParameterABC`, defined in `src/byron/classes/parameter.py`.

## Overview

Two parameters are equal if they have exactly the same class, the same key and the same value. Keys are unique, so in practice a parameter is equal only to itself or to a deep copy of it.

## Pseudocode

```text
if type(self) ≠ type(other): return False                  # (1)
return self.key = other.key and self.value = other.value   # (2)
```

## Steps

1. Parameters of different classes are different.
2. Otherwise compare keys and values.
