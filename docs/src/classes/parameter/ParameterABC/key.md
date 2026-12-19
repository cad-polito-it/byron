> This file is part of [**Byron v0.8**](https://pypi.org/project/byron/)\
> Copyright ©️ 2023-26 Giovanni Squillero and Alberto Tonda\
> SPDX-License-Identifier: [Apache-2.0](https://opensource.org/license/apache-2-0/)

# ParameterABC.key

Property of `ParameterABC`, defined in `src/byron/classes/parameter.py`.

## Overview

The unique key of the parameter. For structural parameters, it is also the key of their `LINK` edge in the genome.

## Pseudocode

```text
return self._key  # (1)
```

## Steps

1. Return `_key`.
