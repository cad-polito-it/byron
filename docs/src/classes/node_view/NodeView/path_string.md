> This file is part of [**Byron v0.8**](https://pypi.org/project/byron/)\
> Copyright ©️ 2023-26 Giovanni Squillero and Alberto Tonda\
> SPDX-License-Identifier: [Apache-2.0](https://opensource.org/license/apache-2-0/)

# NodeView.path_string

Property of `NodeView`, defined in `src/byron/classes/node_view.py`.

## Overview

The path from the top of the structure tree to the node, as node ids joined by dots, without `NODE_ZERO`, e.g. `n1.n3.n7`. It is shown in the debug comments of dumps.

## Pseudocode

```text
return join(str(v) for v in self.path[1:], '.')  # (1)
```

## Steps

1. Take the path of the node without its first element, `NODE_ZERO`, and join the string of each view with dots.
