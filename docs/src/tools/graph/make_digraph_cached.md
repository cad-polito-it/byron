> This file is part of [**Byron v0.8**](https://pypi.org/project/byron/)\
> Copyright ©️ 2023-26 Giovanni Squillero and Alberto Tonda\
> SPDX-License-Identifier: [Apache-2.0](https://opensource.org/license/apache-2-0/)

# make_digraph_cached

Function decorated with `@lru_cache(1024)`, defined in `src/byron/tools/graph.py`.

## Overview

Builds a `networkx.DiGraph` from a tuple of nodes and a tuple of edges, and caches the result on those tuples. Callers share the returned graph, so modifying it corrupts the cache. Only `get_parent_frame_dictionary` calls it, and that is unused (L12).

## Pseudocode

```text
T ← empty DiGraph            # (1)
add nodes to T               # (1)
add edges to T               # (1)
return T                     # (2)
```

## Steps

1. Create an empty directed graph and add the nodes and the edges.
2. Return the graph. Thanks to `lru_cache`, the same object is returned for the same arguments, up to 1,024 entries.
