> This file is part of [**Byron v0.8**](https://pypi.org/project/byron/)\
> Copyright ©️ 2023-26 Giovanni Squillero and Alberto Tonda\
> SPDX-License-Identifier: [Apache-2.0](https://opensource.org/license/apache-2-0/)

# NodeView.__str__

Method of `NodeView`, defined in `src/byron/classes/node_view.py`.

## Overview

A `NodeView` prints as its node, e.g. `n42`. This is what `{_node}` produces in macro texts and labels.

## Pseudocode

```text
return str(self.node)  # (1)
```

## Steps

1. Return `str()` of the node id. `Node` defines only `__repr__`, which `str()` falls back to, so the result is `n` followed by the id.
