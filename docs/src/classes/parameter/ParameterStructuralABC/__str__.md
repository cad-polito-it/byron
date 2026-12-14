# ParameterStructuralABC.__str__

Method of `ParameterStructuralABC`, defined in `/src/byron/classes/parameter.py`.

## Overview

A reference prints as its target node, e.g. `n42`, or `*UNSET*` if it has none.

## Pseudocode

```text
return format(self, '')  # (1)
```

## Steps

1. Delegate to `__format__` with an empty specification.
