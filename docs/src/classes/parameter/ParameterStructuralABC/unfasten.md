> This file is part of [**Byron v0.8**](https://pypi.org/project/byron/)\
> Copyright ©️ 2023-26 Giovanni Squillero and Alberto Tonda\
> SPDX-License-Identifier: [Apache-2.0](https://opensource.org/license/apache-2-0/)

# ParameterStructuralABC.unfasten

Method of `ParameterStructuralABC`, defined in `src/byron/classes/parameter.py`.

## Overview

Detaches the parameter from its node. The `LINK` edge, if any, is left in the graph.

## Pseudocode

```text
self._node_reference ← None  # (1)
```

## Steps

1. Forget the node reference; reading the value afterwards fails in paranoia mode and returns `None` otherwise.
