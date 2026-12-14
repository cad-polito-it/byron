# FrameABC.successors

Abstract property of `FrameABC`, defined in `/src/byron/classes/frame.py`.

## Overview

The list of the syntactic element types that a new instance of the frame unrolls into, in order. The classes built by the factories implement it: a sequence returns its fixed list, an alternative one random element, a bunch a random number of random elements of its pool. It is read once per instance, when the frame is unrolled.

## Pseudocode

```text
return None  # (1)
```

## Steps

1. The abstract body returns `None`; the concrete frame classes override it.
