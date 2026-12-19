> This file is part of [**Byron v0.8**](https://pypi.org/project/byron/)\
> Copyright ©️ 2023-26 Giovanni Squillero and Alberto Tonda\
> SPDX-License-Identifier: [Apache-2.0](https://opensource.org/license/apache-2-0/)

# ParameterStructuralABC.graph

Property of `ParameterStructuralABC`, defined in `src/byron/classes/parameter.py`.

## Overview

The genome graph that contains the node of the parameter.

## Pseudocode

```text
assert self.is_fastened                 # (1)
return self._node_reference.graph       # (2)
```

## Steps

1. In paranoia mode, check that the parameter is fastened.
2. Return the graph; an unfastened parameter raises `AttributeError` without paranoia.
