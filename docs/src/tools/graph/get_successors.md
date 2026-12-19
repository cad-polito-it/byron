> This file is part of [**Byron v0.8**](https://pypi.org/project/byron/)\
> Copyright ©️ 2023-26 Giovanni Squillero and Alberto Tonda\
> SPDX-License-Identifier: [Apache-2.0](https://opensource.org/license/apache-2-0/)

# get_successors

Function, defined in `src/byron/tools/graph.py`.

## Overview

Returns the children of a node in the structure tree, i.e., the targets of its outgoing `FRAMEWORK` edges, in the order of the adjacency of the genome. `LINK` edges (references) are ignored.

Used by the genetic operators `bunch_onepoint_crossover`, `subtree_crossover`, `swap_selement`, `add_macro_to_bunch`, `remove_macro_from_bunch`, `shuffle_macrobunch` and `shuffle_subsections`, directly or through other helpers.

## Pseudocode

```text
return tuple(v for (u, v, t) in out_edges(G, ref.node) if t = FRAMEWORK)  # (1)
```

## Steps

1. Scan the outgoing edges of `ref.node` in `ref.graph` and return, as a tuple, the targets of those whose `_type` is `FRAMEWORK`. The order is the insertion order of the edges, which `set_successors_order` can change, and it is the order of the children in the structure tree and in the phenotype.
