> This file is part of [**Byron v0.8**](https://pypi.org/project/byron/)\
> Copyright ©️ 2023-26 Giovanni Squillero and Alberto Tonda\
> SPDX-License-Identifier: [Apache-2.0](https://opensource.org/license/apache-2-0/)

# _parent

Private function, defined in `src/byron/operators/unused_tools.py`.

## Overview

Returns the parent of a node in the structure tree, i.e., the source of its incoming `FRAMEWORK` edge, or `NODE_ZERO` if it has none. It is used only by `_is_head`; nothing else in Byron calls it.

## Pseudocode

```text
return first u of the FRAMEWORK edges u → n, or NODE_ZERO  # (1)
```

## Steps

1. Scan the incoming edges of the node and return the source of the first `FRAMEWORK` one; if there is none, return `NODE_ZERO`.
