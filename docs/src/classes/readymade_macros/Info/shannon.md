> This file is part of [**Byron v0.8**](https://pypi.org/project/byron/)\
> Copyright ©️ 2023-26 Giovanni Squillero and Alberto Tonda\
> SPDX-License-Identifier: [Apache-2.0](https://opensource.org/license/apache-2-0/)

# Info.shannon

Property of `Info`, defined in `src/byron/classes/readymade_macros.py`.

## Overview

The contribution of the macro to the "message" used for entropy computations: a one-element list with the hash of its class.

## Pseudocode

```text
return [hash(class(self))]  # (1)
```

## Steps

1. Return a list with the hash of the class of the macro.
