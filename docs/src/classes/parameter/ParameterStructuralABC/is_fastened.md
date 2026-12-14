# ParameterStructuralABC.is_fastened

Property of `ParameterStructuralABC`, defined in `/src/byron/classes/parameter.py`.

## Overview

Tells whether the parameter is bound to a node.

## Pseudocode

```text
return self._node_reference is not None  # (1)
```

## Steps

1. Return whether a node reference is stored.
