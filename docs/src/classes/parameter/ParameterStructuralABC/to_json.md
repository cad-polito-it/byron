# ParameterStructuralABC.to_json

Method of `ParameterStructuralABC`, defined in `/src/byron/classes/parameter.py`.

## Overview

Returns the reference as JSON-able data: the id of the target node, or `None` if it is unset.

## Pseudocode

```text
return {target: None if self.value is None else int(self.value)}  # (1)
```

## Steps

1. Read the current target from the genome and return it as a plain integer.
