# MacroZero.shannon

Property of `MacroZero`, defined in `/src/byron/classes/readymade_macros.py`.

## Overview

The contribution of the macro to the "message" used for entropy computations: a one-element list with the hash of its class. It is the same as `Macro.shannon`.

## Pseudocode

```text
return [hash(class(self))]  # (1)
```

## Steps

1. Return a list with the hash of the class of the macro.
