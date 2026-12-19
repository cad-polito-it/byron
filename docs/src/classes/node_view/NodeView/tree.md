> This file is part of [**Byron v0.8**](https://pypi.org/project/byron/)\
> Copyright ©️ 2023-26 Giovanni Squillero and Alberto Tonda\
> SPDX-License-Identifier: [Apache-2.0](https://opensource.org/license/apache-2-0/)

# NodeView.tree

Cached property of `NodeView`, defined in `src/byron/classes/node_view.py`.

## Overview

The structure tree of the genome that contains the node (`FRAMEWORK` edges only), cached in the view at the first access.

## Pseudocode

```text
return get_structure(G)  # (1)
```

## Steps

1. Return the structure tree of the graph, which is itself shared through the cache of `get_structure`.
