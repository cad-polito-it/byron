> This file is part of [**Byron v0.8**](https://pypi.org/project/byron/)\
> Copyright ©️ 2023-26 Giovanni Squillero and Alberto Tonda\
> SPDX-License-Identifier: [Apache-2.0](https://opensource.org/license/apache-2-0/)

# Individual.nodes

Property of `Individual`, defined in `src/byron/classes/individual.py`.

## Overview

Returns all the node ids of the genome in a reliable order: the depth-first preorder of the structure tree from `NODE_ZERO`, with the children of each node in the order of their edges, which is the order of the phenotype.

## Pseudocode

```text
return tuple(dfs_preorder(self.structure_tree))  # (1)
```

## Steps

1. Visit the structure tree depth-first in preorder and return the nodes as a tuple. Without a source, NetworkX starts from the nodes in graph order, i.e., from `NODE_ZERO`, so every node of a well-formed genome is listed once.
