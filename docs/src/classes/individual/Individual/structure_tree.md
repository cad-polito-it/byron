> This file is part of [**Byron v0.8**](https://pypi.org/project/byron/)\
> Copyright ©️ 2023-26 Giovanni Squillero and Alberto Tonda\
> SPDX-License-Identifier: [Apache-2.0](https://opensource.org/license/apache-2-0/)

# Individual.structure_tree

Property of `Individual`, defined in `src/byron/classes/individual.py`.

## Overview

The structure tree of the individual: a `DiGraph` with all the nodes of the genome and only its `FRAMEWORK` edges. It is shared through the cache of `get_structure` and must not be modified.

## Pseudocode

```text
T ← get_structure(self._genome)     # (1)
assert T is an arborescence         # (2)
return T                            # (3)
```

## Steps

1. Build, or fetch from the cache, the structure graph of the genome.
2. In paranoia mode, check that it is an arborescence: a tree rooted in `NODE_ZERO` with every edge pointing away from it.
3. Return it.
