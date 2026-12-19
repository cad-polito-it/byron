> This file is part of [**Byron v0.8**](https://pypi.org/project/byron/)\
> Copyright ©️ 2023-26 Giovanni Squillero and Alberto Tonda\
> SPDX-License-Identifier: [Apache-2.0](https://opensource.org/license/apache-2-0/)

# ParameterStructuralABC.value

Property of `ParameterStructuralABC`, with a setter, defined in `src/byron/classes/parameter.py`.

## Overview

The target of the reference: the node reached by the `LINK` edge that leaves the parameter's node with the parameter's key, or `None` if there is no such edge. Setting it moves the edge. The setter accepts a node or a `NodeReference` to a node of the same graph, and does not check the target with `is_correct`.

## Pseudocode

```text
get:
    assert self.is_fastened                                              # (1)
    if self._node_reference is None: return None                         # (1)
    return first v of the edges (node, v, key) with key = self.key, else None  # (2)
set(target):
    old ← self.value                                                     # (3)
    t ← target.node if target is a NodeReference else target             # (4)
    if target is a NodeReference: assert target.graph is the same graph  # (4)
    if old is not None: remove edge (node, old, self.key)                # (5)
    if t is not None: add edge node → t with key = self.key, _type = LINK  # (6)
```

## Steps

1. The getter checks, in paranoia mode, that the parameter is fastened; otherwise it returns `None`.
2. Scan the outgoing edges of the node and return the target of the one whose key is the parameter's key. Copying an edge without its key, as the crossovers do, therefore loses the reference (known bug C1).
3. The setter first reads the current target.
4. Accept either a node or a `NodeReference`, checking in paranoia mode that the latter belongs to the same graph.
5. Remove the current edge, if any.
6. Add the new `LINK` edge, unless the new target is `None`, which unsets the reference.
