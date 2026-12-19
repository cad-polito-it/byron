> This file is part of [**Byron v0.8**](https://pypi.org/project/byron/)\
> Copyright ©️ 2023-26 Giovanni Squillero and Alberto Tonda\
> SPDX-License-Identifier: [Apache-2.0](https://opensource.org/license/apache-2-0/)

# NodeView.graph

Property of `NodeView`, defined in `src/byron/classes/node_view.py`.

## Overview

The genome graph that contains the node.

## Pseudocode

```text
return self.ref.graph  # (1)
```

## Steps

1. Return the graph of the underlying `NodeReference`.
