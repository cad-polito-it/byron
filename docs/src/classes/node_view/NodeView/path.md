> This file is part of [**Byron v0.8**](https://pypi.org/project/byron/)\
> Copyright ©️ 2023-26 Giovanni Squillero and Alberto Tonda\
> SPDX-License-Identifier: [Apache-2.0](https://opensource.org/license/apache-2-0/)

# NodeView.path

Cached property of `NodeView`, defined in `src/byron/classes/node_view.py`.

## Overview

The `NodeView`s of the nodes from `NODE_ZERO` to the node itself, following the structure tree upward. It is cached at the first access.

## Pseudocode

```text
path ← [];  n ← node                                             # (1)
while n > 0:                                                     # (2)
    path += [NodeView(NodeReference(G, n))]                      # (2)
    n ← source of the FRAMEWORK edge entering n                  # (2)
path += [NodeView(NodeReference(G, n))]                          # (3)
return reversed(path) as a tuple                                 # (4)
```

## Steps

1. Start from the node.
2. While the node is not `NODE_ZERO`, add its view and move to its framework parent; a node without one raises `StopIteration`.
3. Add the view of `NODE_ZERO`.
4. Return the views from `NODE_ZERO` down to the node.
