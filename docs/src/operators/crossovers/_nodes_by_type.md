> This file is part of [**Byron v0.8**](https://pypi.org/project/byron/)\
> Copyright ©️ 2023-26 Giovanni Squillero and Alberto Tonda\
> SPDX-License-Identifier: [Apache-2.0](https://opensource.org/license/apache-2-0/)

# _nodes_by_type

Private function, defined in `src/byron/operators/crossovers.py`.

## Overview

Maps the type of each node of a genome accepted by a predicate (`_is_bunch` or `_is_inner_frame`) to the list of its nodes. Types appear in the order of the nodes, never in the order of a set: classes hash by their ids, strings whose hashes Python randomizes in each process, so the order of a set of classes would differ between processes, and seeded runs would not be reproducible.

Used by the genetic operators `bunch_onepoint_crossover` and `subtree_crossover`, directly or through other helpers.

## Pseudocode

```text
nodes ← {}                                                                 # (1)
for each node n of G, in order:                                            # (2)
    if accept(G, n): append n to nodes[type of n's selement]              # (2)
return nodes                                                               # (3)
```

## Steps

1. Start with an empty dictionary, which keeps the insertion order.
2. Add each accepted node to the list of its type.
3. Return the dictionary.
