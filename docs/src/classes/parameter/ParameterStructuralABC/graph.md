# ParameterStructuralABC.graph

Property of `ParameterStructuralABC`, defined in `/src/byron/classes/parameter.py`.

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
