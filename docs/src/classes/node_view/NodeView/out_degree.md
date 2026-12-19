> This file is part of [**Byron v0.8**](https://pypi.org/project/byron/)\
> Copyright ©️ 2023-26 Giovanni Squillero and Alberto Tonda\
> SPDX-License-Identifier: [Apache-2.0](https://opensource.org/license/apache-2-0/)

# NodeView.out_degree

Cached property of `NodeView`, defined in `src/byron/classes/node_view.py`.

## Overview

The number of children of the node in the structure tree, i.e., its outgoing `FRAMEWORK` edges; references are not counted. The size checks of bunches use it. It is cached at the first access, so a view must not be reused after the genome changes.

## Pseudocode

```text
return |{(u, v, t) ∈ out_edges(node) | t = FRAMEWORK}|  # (1)
```

## Steps

1. Count the outgoing edges of the node whose `_type` is `FRAMEWORK`.
