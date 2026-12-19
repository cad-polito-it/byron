> This file is part of [**Byron v0.8**](https://pypi.org/project/byron/)\
> Copyright ©️ 2023-26 Giovanni Squillero and Alberto Tonda\
> SPDX-License-Identifier: [Apache-2.0](https://opensource.org/license/apache-2-0/)

# get_siblings

Function, defined in `src/byron/tools/graph.py`.

## Overview

Returns all the children of the parent of a node in the structure tree: the node itself and its siblings, in the order of the adjacency of the genome. Local references use it to find their potential targets.

## Pseudocode

```text
assert ref.node ≠ NODE_ZERO                                       # (1)
return get_successors(NodeReference(G, get_predecessor(ref)))    # (2)
```

## Steps

1. In paranoia mode, check that the node is not `NODE_ZERO`, which has no parent.
2. Find the parent of the node with `get_predecessor` and return its children with `get_successors`. The node itself is included.
