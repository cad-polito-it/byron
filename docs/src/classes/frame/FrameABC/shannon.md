# FrameABC.shannon

Property of `FrameABC`, defined in `/src/byron/classes/frame.py`.

## Overview

The contribution of the frame to the "message" used for entropy computations: a one-element list with the hash of its class.

## Pseudocode

```text
return [hash(class(self))]  # (1)
```

## Steps

1. Return a list with the hash of the class of the frame. `SElementMeta.__hash__` hashes the `BYRON_CLASS_ID`, so frames of the same class contribute the same symbol.
