> This file is part of [**Byron v0.8**](https://pypi.org/project/byron/)\
> Copyright ©️ 2023-26 Giovanni Squillero and Alberto Tonda\
> SPDX-License-Identifier: [Apache-2.0](https://opensource.org/license/apache-2-0/)

# NodeView.make

Static method of `NodeView`, defined in `src/byron/classes/node_view.py`.

## Overview

A convenience constructor: builds a view from a graph and a node id, converting the id to a `Node`.

## Pseudocode

```text
return NodeView(NodeReference(G, Node(n)))  # (1)
```

## Steps

1. Wrap `n` in a `Node` (without touching the global counter), build the reference and return a view of it.
