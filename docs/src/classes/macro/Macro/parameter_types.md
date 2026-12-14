# Macro.parameter_types

Property of `Macro`, defined in `/src/byron/classes/macro.py`.

## Overview

The parameters of the macro, as a dictionary from their name to their parameter class. `_unroll_macro` instantiates one parameter per entry in each new node.

## Pseudocode

```text
return self.PARAMETERS  # (1)
```

## Steps

1. Return the class attribute `PARAMETERS`, not a copy.
