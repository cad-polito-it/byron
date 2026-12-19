> This file is part of [**Byron v0.8**](https://pypi.org/project/byron/)\
> Copyright ©️ 2023-26 Giovanni Squillero and Alberto Tonda\
> SPDX-License-Identifier: [Apache-2.0](https://opensource.org/license/apache-2-0/)

# NodeView.parent

Cached property of `NodeView`, defined in `src/byron/classes/node_view.py`.

## Overview

A `NodeView` of the parent of the node in the structure tree; for `NODE_ZERO`, or a node without a framework parent, a view of `NODE_ZERO`. It is cached at the first access.

## Pseudocode

```text
u ← first source of a FRAMEWORK edge entering node, else 0  # (1)
return NodeView(NodeReference(G, u))                        # (2)
```

## Steps

1. Find the source of the incoming `FRAMEWORK` edge, defaulting to `0`.
2. Return a view of it. The default `0` is a plain `int`, not `Node(0)`.
