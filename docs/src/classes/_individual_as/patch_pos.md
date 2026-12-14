# patch_pos

Function, defined in `/src/byron/classes/_individual_as.py`.

## Overview

Meant to flip a layout horizontally and/or vertically so that the nodes appear in depth-first order from left to right and top to bottom. Each `if`/`elif` pair repeats the same comparison, so the horizontal counter can only decrease and the vertical one only increase: the plots are always flipped vertically and never horizontally (known bug L16).

## Pseudocode

```text
order ← [n ∈ dfs_preorder(G, NODE_ZERO) | n ∈ pos]               # (1)
sx, sy ← 0, 0
for consecutive (a, b) in order:                                  # (2)
    if x(a) > x(b): sx −= 1                                       # (2)
    else if x(a) > x(b): sx += 1                                  # (2) unreachable
    if y(a) > y(b): sy += 1                                       # (2)
    else if y(a) > y(b): sy −= 1                                  # (2) unreachable
if sx > 0: negate every x                                         # (3) never
if sy ≥ 0: negate every y                                         # (3) always
```

## Steps

1. List the laid-out nodes in depth-first preorder of the tree.
2. For each pair of consecutive nodes, compare their coordinates. The second branch of each pair repeats the first condition, so it never runs.
3. Negate all x coordinates if `sx > 0`, which never happens, and all y coordinates if `sy >= 0`, which always happens. The positions are modified in place.
