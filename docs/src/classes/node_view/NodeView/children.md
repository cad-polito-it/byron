> This file is part of [**Byron v0.8**](https://pypi.org/project/byron/)\
> Copyright ©️ 2023-26 Giovanni Squillero and Alberto Tonda\
> SPDX-License-Identifier: [Apache-2.0](https://opensource.org/license/apache-2-0/)

# NodeView.children

Property of `NodeView`, defined in `src/byron/classes/node_view.py`.

## Overview

The `NodeView`s of the children of the node in the structure tree, in the adjacency order of the genome. It is recomputed at every access.

## Pseudocode

```text
return [NodeView(NodeReference(G, v)) for (u, v, t) in out_edges(node) if t = FRAMEWORK]  # (1)
```

## Steps

1. Return a view of the target of every outgoing `FRAMEWORK` edge.
