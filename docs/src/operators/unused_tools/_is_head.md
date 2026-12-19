> This file is part of [**Byron v0.8**](https://pypi.org/project/byron/)\
> Copyright ©️ 2023-26 Giovanni Squillero and Alberto Tonda\
> SPDX-License-Identifier: [Apache-2.0](https://opensource.org/license/apache-2-0/)

# _is_head

Private function, defined in `src/byron/operators/unused_tools.py`.

## Overview

Tells whether the first macro above a node in the structure tree is a `MacroZero`, i.e., whether the node belongs directly to the body or to a subtree hung from `NODE_ZERO`, rather than being nested in another macro. It is used only by `group_selements`.

## Pseudocode

```text
n ← _parent(G, n)                                       # (1)
while G.nodes[n]._type ≠ MACRO: n ← _parent(G, n)       # (2)
return G.nodes[n]._selement is a MacroZero              # (3)
```

## Steps

1. Move to the parent of the node.
2. Climb the structure tree until a `MACRO` node is reached. `NODE_ZERO` holds a `MacroZero`, so the loop always ends.
3. Return whether that macro is a `MacroZero`.
