> This file is part of [**Byron v0.8**](https://pypi.org/project/byron/)\
> Copyright ©️ 2023-26 Giovanni Squillero and Alberto Tonda\
> SPDX-License-Identifier: [Apache-2.0](https://opensource.org/license/apache-2-0/)

# NodeView.node

Property of `NodeView`, defined in `src/byron/classes/node_view.py`.

## Overview

The id of the node.

## Pseudocode

```text
return self.ref.node  # (1)
```

## Steps

1. Return the node of the underlying `NodeReference`.
