> This file is part of [**Byron v0.8**](https://pypi.org/project/byron/)\
> Copyright ©️ 2023-26 Giovanni Squillero and Alberto Tonda\
> SPDX-License-Identifier: [Apache-2.0](https://opensource.org/license/apache-2-0/)

# NodeView.node_attributes

Cached property of `NodeView`, defined in `src/byron/classes/node_view.py`.

## Overview

A copy of all the attributes of the node (`_type`, `_selement`, parameters, …), computed at the first access and then cached in the view. Despite the annotation, it is a plain `dict`, not a `ValueBag`.

## Pseudocode

```text
return dict(G.nodes[node])  # (1)
```

## Steps

1. Return a shallow copy of the attribute dictionary of the node; later changes to the node are not reflected.
