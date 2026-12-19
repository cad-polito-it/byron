> This file is part of [**Byron v0.8**](https://pypi.org/project/byron/)\
> Copyright ©️ 2023-26 Giovanni Squillero and Alberto Tonda\
> SPDX-License-Identifier: [Apache-2.0](https://opensource.org/license/apache-2-0/)

# patch_pos

Function, defined in `src/byron/classes/_individual_as.py`.

## Overview

Flips a layout horizontally and/or vertically, in place, so that the nodes appear in depth-first order from left to right and from top to bottom. An axis is flipped when the steps of the preorder that go the wrong way along it prevail. Before 17-Dec-2026 each `if`/`elif` pair repeated the same comparison, so the plots were always flipped vertically and never horizontally (known bug L16).

## Pseudocode

```text
order ← [n ∈ dfs_preorder(G, NODE_ZERO) | n ∈ pos]               # (1)
right ← Σ sign(x(b) − x(a)) for consecutive (a, b) in order       # (2)
down ← Σ sign(y(a) − y(b)) for consecutive (a, b) in order        # (2)
if right < 0: negate every x                                      # (3)
if down < 0: negate every y                                       # (3)
```

## Steps

1. List the laid-out nodes in depth-first preorder of the tree.
2. For each pair of consecutive nodes, count +1 for a step to the right (or down) and −1 for a step to the left (or up). The comparisons are converted to integers, since the layouts of networkx give NumPy arrays, whose booleans do not subtract.
3. Negate all the x coordinates if the preorder goes mostly left, and all the y coordinates if it goes mostly up, as `multipartite_layout` does with the depth.
