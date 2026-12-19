> This file is part of [**Byron v0.8**](https://pypi.org/project/byron/)\
> Copyright ©️ 2023-26 Giovanni Squillero and Alberto Tonda\
> SPDX-License-Identifier: [Apache-2.0](https://opensource.org/license/apache-2-0/)

# NodeView.node_type

Property of `NodeView`, defined in `src/byron/classes/node_view.py`.

## Overview

The kind of the node, the `_type` attribute: `macro` or `frame`. Despite the annotation, it is a string, not a type.

## Pseudocode

```text
return G.nodes[node]._type  # (1)
```

## Steps

1. Return the `_type` attribute of the node.
