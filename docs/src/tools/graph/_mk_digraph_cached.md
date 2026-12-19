> This file is part of [**Byron v0.8**](https://pypi.org/project/byron/)\
> Copyright ©️ 2023-26 Giovanni Squillero and Alberto Tonda\
> SPDX-License-Identifier: [Apache-2.0](https://opensource.org/license/apache-2-0/)

# _mk_digraph_cached

Private function decorated with `@lru_cache(1024)`, defined in `src/byron/tools/graph.py`.

## Overview

Builds a `networkx.DiGraph` from a tuple of nodes and a tuple of edges, caching the result. It is the cache behind `get_structure`, and the same as `make_digraph_cached`, with a separate cache.

Used by the genetic operators `bunch_onepoint_crossover`, `subtree_crossover`, `swap_selement`, `random_individual` and `add_macro_to_bunch`, directly or through other helpers.

## Pseudocode

```text
T ← empty DiGraph;  add nodes;  add edges  # (1)
return T                                   # (2)
```

## Steps

1. Create an empty directed graph and add the nodes and the edges, in the given order.
2. Return it. The same object is returned for equal arguments, up to 1,024 entries, so callers must not modify it.
