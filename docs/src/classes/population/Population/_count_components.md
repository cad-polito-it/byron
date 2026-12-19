> This file is part of [**Byron v0.8**](https://pypi.org/project/byron/)\
> Copyright ©️ 2023-26 Giovanni Squillero and Alberto Tonda\
> SPDX-License-Identifier: [Apache-2.0](https://opensource.org/license/apache-2-0/)

# Population._count_components

Private static method of `Population`, defined in `src/byron/classes/population.py`.

## Overview

Counts the weakly connected components of the genome of an individual once `NODE_ZERO` is removed; a well-formed individual has exactly one. Nothing in Byron calls it.

## Pseudocode

```text
H ← MultiDiGraph with the edges of i.G                    # (1)
remove NODE_ZERO from H                                   # (2)
return number of weakly connected components of H         # (3)
```

## Steps

1. Copy the edges of the genome, without attributes; isolated nodes are not copied.
2. Remove `NODE_ZERO` and its edges.
3. Return the number of weakly connected components.
