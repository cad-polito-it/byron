> This file is part of [**Byron v0.8**](https://pypi.org/project/byron/)\
> Copyright ©️ 2023-26 Giovanni Squillero and Alberto Tonda\
> SPDX-License-Identifier: [Apache-2.0](https://opensource.org/license/apache-2-0/)

# ParameterStructuralABC.__init__

Method of `ParameterStructuralABC`, defined in `src/byron/classes/parameter.py`.

## Overview

Initializes a structural parameter, i.e., a reference to another node (`local_reference`, `global_reference`). Its value is not stored in the object but as a `LINK` edge of the genome, from its own node to the target, keyed by the parameter's key; so the parameter must first be fastened to its node.

## Pseudocode

```text
super().__init__()             # (1)
self._node_reference ← None    # (2)
```

## Steps

1. Initialize as any parameter: a new key and `_value = None` (unused).
2. Start unfastened, without a node.
