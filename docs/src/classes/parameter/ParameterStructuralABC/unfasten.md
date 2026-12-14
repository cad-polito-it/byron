# ParameterStructuralABC.unfasten

Method of `ParameterStructuralABC`, defined in `/src/byron/classes/parameter.py`.

## Overview

Detaches the parameter from its node. The `LINK` edge, if any, is left in the graph.

## Pseudocode

```text
self._node_reference ← None  # (1)
```

## Steps

1. Forget the node reference; reading the value afterwards fails in paranoia mode and returns `None` otherwise.
