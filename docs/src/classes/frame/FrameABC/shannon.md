> This file is part of [**Byron v0.8**](https://pypi.org/project/byron/)\
> Copyright ©️ 2023-26 Giovanni Squillero and Alberto Tonda\
> SPDX-License-Identifier: [Apache-2.0](https://opensource.org/license/apache-2-0/)

# FrameABC.shannon

Property of `FrameABC`, defined in `src/byron/classes/frame.py`.

## Overview

The contribution of the frame to the "message" used for entropy computations: a one-element list with the hash of its class.

## Pseudocode

```text
return [hash(class(self))]  # (1)
```

## Steps

1. Return a list with the hash of the class of the frame. `SElementMeta.__hash__` hashes the `BYRON_CLASS_ID`, so frames of the same class contribute the same symbol.
