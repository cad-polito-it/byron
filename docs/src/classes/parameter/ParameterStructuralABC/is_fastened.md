> This file is part of [**Byron v0.8**](https://pypi.org/project/byron/)\
> Copyright ©️ 2023-26 Giovanni Squillero and Alberto Tonda\
> SPDX-License-Identifier: [Apache-2.0](https://opensource.org/license/apache-2-0/)

# ParameterStructuralABC.is_fastened

Property of `ParameterStructuralABC`, defined in `src/byron/classes/parameter.py`.

## Overview

Tells whether the parameter is bound to a node.

## Pseudocode

```text
return self._node_reference is not None  # (1)
```

## Steps

1. Return whether a node reference is stored.
