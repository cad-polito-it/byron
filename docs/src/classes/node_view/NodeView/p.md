> This file is part of [**Byron v0.8**](https://pypi.org/project/byron/)\
> Copyright ©️ 2023-26 Giovanni Squillero and Alberto Tonda\
> SPDX-License-Identifier: [Apache-2.0](https://opensource.org/license/apache-2-0/)

# NodeView.p

Cached property of `NodeView`, defined in `src/byron/classes/node_view.py`.

## Overview

The values of the parameters of the node, as a read-only `ValueBag`, so that they can be read as `view.p.name`. It is computed at the first access and cached.

## Pseudocode

```text
return ValueBag({k: v.value for (k, v) in G.nodes[node] if v is a ParameterABC})  # (1)
```

## Steps

1. Collect the value of every attribute of the node that is a parameter, under its name, and wrap them in a `ValueBag`.
