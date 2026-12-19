> This file is part of [**Byron v0.8**](https://pypi.org/project/byron/)\
> Copyright ©️ 2023-26 Giovanni Squillero and Alberto Tonda\
> SPDX-License-Identifier: [Apache-2.0](https://opensource.org/license/apache-2-0/)

# initialize_subtree

Function, defined in `src/byron/operators/graph_tools.py`.

## Overview

Gives a random initial value to every parameter in the subtree rooted at a node, by calling `mutate(1)` on each one. For structural parameters this chooses the target of the reference and creates the `LINK` edge; a global reference may even create a new target subtree elsewhere in the genome.

Used by the genetic operators `random_individual` and `add_macro_to_bunch`, directly or through other helpers.

## Pseudocode

```text
for (n, p) in get_node_parameters(G, root):                                # (1)
    assert p.value is None or (p is shared and p is not owner)             # (2)
    p.mutate(1)                                                            # (3)
```

## Steps

1. List the `(node, parameter)` pairs of all the nodes reached by a depth-first visit of the structure tree from the node (`get_node_parameters` with `root`). The list is computed before any mutation, so new nodes created by global references are not initialized here.
2. In paranoia mode, check that each parameter is still uninitialized, unless it is a shared parameter that this node does not own.
3. Call `mutate(1)` on the parameter.
