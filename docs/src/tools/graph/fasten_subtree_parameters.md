> This file is part of [**Byron v0.8**](https://pypi.org/project/byron/)\
> Copyright ©️ 2023-26 Giovanni Squillero and Alberto Tonda\
> SPDX-License-Identifier: [Apache-2.0](https://opensource.org/license/apache-2-0/)

# fasten_subtree_parameters

Function, defined in `src/byron/tools/graph.py`.

## Overview

Binds every structural parameter (local or global reference) in a subtree to the node that holds it, so that each reference knows its graph and its owner node. It must be called whenever nodes are created, copied or relabeled.

Used by the genetic operators `random_individual` and `add_macro_to_bunch`, directly or through other helpers.

## Pseudocode

```text
for (n, p) in get_node_parameters(G, root):           # (1)
    if p is a ParameterStructuralABC:                 # (2)
        p.fasten(NodeReference(G, n))                 # (2)
```

## Steps

1. List the `(node, parameter)` pairs of the subtree of the node, following the structure tree only.
2. For each structural parameter, call `fasten` with a reference to its own node. The parameter records the graph and the node and takes a fresh key; if its node already has a `LINK` edge with the old key, the edge is re-created with the new key, so the reference keeps its target.
