> This file is part of [**Byron v0.8**](https://pypi.org/project/byron/)\
> Copyright ©️ 2023-26 Giovanni Squillero and Alberto Tonda\
> SPDX-License-Identifier: [Apache-2.0](https://opensource.org/license/apache-2-0/)

# NodeView.selement

Property of `NodeView`, defined in `src/byron/classes/node_view.py`.

## Overview

The syntactic element instance (frame or macro) stored in the node.

## Pseudocode

```text
return G.nodes[node]._selement  # (1)
```

## Steps

1. Return the `_selement` attribute of the node.
