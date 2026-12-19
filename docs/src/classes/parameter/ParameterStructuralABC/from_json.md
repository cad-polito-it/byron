> This file is part of [**Byron v0.8**](https://pypi.org/project/byron/)\
> Copyright ©️ 2023-26 Giovanni Squillero and Alberto Tonda\
> SPDX-License-Identifier: [Apache-2.0](https://opensource.org/license/apache-2-0/)

# ParameterStructuralABC.from_json

Method of `ParameterStructuralABC`, defined in `src/byron/classes/parameter.py`.

## Overview

Restores the reference from the data written by `to_json`, by adding the `LINK` edge to the saved target. The parameter must already be fastened to its node, and the target node must exist; `Individual.from_json` restores references last for this reason.

## Pseudocode

```text
t ← data.target (None if missing)                               # (1)
if t is not None and Node(t) ∉ self.graph: raise SerializationError  # (2)
self.value ← None if t is None else Node(t)                     # (3)
```

## Steps

1. Read the saved target; a missing key counts as `None`.
2. If the target node does not exist in the graph, raise `SerializationError`.
3. Set the value through the setter, which adds the `LINK` edge (or nothing for `None`).
