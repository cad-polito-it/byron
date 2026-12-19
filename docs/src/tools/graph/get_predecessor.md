> This file is part of [**Byron v0.8**](https://pypi.org/project/byron/)\
> Copyright ©️ 2023-26 Giovanni Squillero and Alberto Tonda\
> SPDX-License-Identifier: [Apache-2.0](https://opensource.org/license/apache-2-0/)

# get_predecessor

Function, defined in `src/byron/tools/graph.py`.

## Overview

Returns the parent of a node in the structure tree, i.e., the source of its incoming `FRAMEWORK` edge, or `0` (`NODE_ZERO`) if there is none.

Used by the genetic operators `subtree_crossover` and `swap_selement`, directly or through other helpers.

## Pseudocode

```text
return first u of (u, v, t) in in_edges(G, ref.node) with t = FRAMEWORK, else 0  # (1)
```

## Steps

1. Scan the incoming edges of `ref.node` and return the source of the first one whose `_type` is `FRAMEWORK`. Every node but `NODE_ZERO` has exactly one, so the default `0` is returned for `NODE_ZERO` itself and for detached nodes.
