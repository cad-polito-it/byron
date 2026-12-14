# Macro.shannon

Property of `Macro`, defined in `/src/byron/classes/macro.py`.

## Overview

The contribution of the macro to the "message" used for entropy computations: a one-element list with the hash of its class.

## Pseudocode

```text
return [hash(class(self))]  # (1)
```

## Steps

1. Return a list with the hash of the class of the macro.
