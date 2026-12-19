> This file is part of [**Byron v0.8**](https://pypi.org/project/byron/)\
> Copyright ©️ 2023-26 Giovanni Squillero and Alberto Tonda\
> SPDX-License-Identifier: [Apache-2.0](https://opensource.org/license/apache-2-0/)

# _is_bunch

Private function, defined in `src/byron/operators/crossovers.py`.

## Overview

Tells whether a node of a genome is a bunch, of macros (`MacroBunch`) or of frames (`FrameBunch`). Used by `bunch_onepoint_crossover` to find the bunches it can recombine.

## Pseudocode

```text
return the selement of node is a MacroBunch or a FrameBunch                # (1)
```

## Steps

1. Check the class of the selement of the node.
