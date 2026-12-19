> This file is part of [**Byron v0.8**](https://pypi.org/project/byron/)\
> Copyright ©️ 2023-26 Giovanni Squillero and Alberto Tonda\
> SPDX-License-Identifier: [Apache-2.0](https://opensource.org/license/apache-2-0/)

# FrameABC.successors

Abstract property of `FrameABC`, defined in `src/byron/classes/frame.py`.

## Overview

The list of the syntactic element types that a new instance of the frame unrolls into, in order. The classes built by the factories implement it: a sequence returns its fixed list, an alternative one random element, a bunch a random number of random elements of its pool. It is read once per instance, when the frame is unrolled.

## Pseudocode

```text
return None  # (1)
```

## Steps

1. The abstract body returns `None`; the concrete frame classes override it.
