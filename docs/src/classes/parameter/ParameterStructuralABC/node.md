# ParameterStructuralABC.node

Property of `ParameterStructuralABC`, defined in `/src/byron/classes/parameter.py`.

## Overview

The node that holds the parameter, i.e., the source of its `LINK` edge.

## Pseudocode

```text
assert self.is_fastened                 # (1)
return self._node_reference.node        # (2)
```

## Steps

1. In paranoia mode, check that the parameter is fastened.
2. Return the node.
