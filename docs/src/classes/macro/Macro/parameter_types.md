> This file is part of [**Byron v0.8**](https://pypi.org/project/byron/)\
> Copyright ©️ 2023-26 Giovanni Squillero and Alberto Tonda\
> SPDX-License-Identifier: [Apache-2.0](https://opensource.org/license/apache-2-0/)

# Macro.parameter_types

Property of `Macro`, defined in `src/byron/classes/macro.py`.

## Overview

The parameters of the macro, as a dictionary from their name to their parameter class. `_unroll_macro` instantiates one parameter per entry in each new node.

## Pseudocode

```text
return self.PARAMETERS  # (1)
```

## Steps

1. Return the class attribute `PARAMETERS`, not a copy.
