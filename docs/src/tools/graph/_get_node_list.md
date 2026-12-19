> This file is part of [**Byron v0.8**](https://pypi.org/project/byron/)\
> Copyright ©️ 2023-26 Giovanni Squillero and Alberto Tonda\
> SPDX-License-Identifier: [Apache-2.0](https://opensource.org/license/apache-2-0/)

# _get_node_list

Private function, defined in `src/byron/tools/graph.py`.

## Overview

Returns the nodes of a genome, optionally restricted to a node type (`FRAME`, `MACRO`) and/or to the subtree of `root` in the structure tree. Nothing in Byron calls it; a `TODO` in the code asks why and where it is used.

## Pseudocode

```text
if root is None:                                                              # (1)
    return tuple(n ∈ G.nodes | type_ is None or G.nodes[n]._type = type_)    # (1)
T ← get_structure(G)                                                          # (2)
return tuple(n ∈ dfs_preorder(T, root) | type_ is None or G.nodes[n]._type = type_)  # (2)
```

## Steps

1. Without `root`, return all the nodes of the genome whose `_type` equals `type_` (or all of them if `type_` is `None`).
2. With `root`, return the nodes of the same kind reached by a depth-first, preorder visit of the structure tree from `root`.
