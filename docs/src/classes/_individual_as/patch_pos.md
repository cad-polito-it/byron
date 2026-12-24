# patch_pos

| 🖌️ |  |
| --- | --- |
| **Source** | [`classes/_individual_as.py`](https://github.com/cad-polito-it/byron/blob/alpha/src/byron/classes/_individual_as.py) |
| **Code time** | 24-Dec-2026 12:56:41 |
| **Commit** | [`ff19574`](https://github.com/cad-polito-it/byron/commit/ff19574a683a44e6d08eaf9677da57b21986619f) *style(src): annotate and document the code, and keep the earlier fixes* |
| **Doc time** | 24-Dec-2026 13:35:13 |

## Overview

Fixes the orientation of a layout in place: the layouts of NetworkX place layers arbitrarily, so the positions are mirrored horizontally and/or vertically until a depth-first walk of the tree mostly goes rightward and downward. Used by [`forest_figure`](forest_figure.md).

## Pseudocode

```text
order ← DFS preorder of G from NODE_ZERO, restricted to pos     # [1]
rightward ← Σ sign(x(b) − x(a)) over consecutive pairs          # [2]
downward  ← Σ sign(y(a) − y(b)) over consecutive pairs          # [2]
if rightward < 0: x ← −x                                        # [3]
if downward < 0:  y ← −y                                        # [4]
```

## Implementation

```python
def patch_pos(
    G: nx.DiGraph,
    pos: dict,
) -> None:
    # [step 1]
    pos_order = [n for n in list(nx.dfs_preorder_nodes(G, NODE_ZERO)) if n in pos]
    steps = list(zip(pos_order, pos_order[1:]))
    # [step 2]
    # int(): NumPy booleans do not subtract
    rightward = sum(int(pos[b][0] > pos[a][0]) - int(pos[b][0] < pos[a][0]) for a, b in steps)
    downward = sum(int(pos[b][1] < pos[a][1]) - int(pos[b][1] > pos[a][1]) for a, b in steps)
    # [step 3]
    if rightward < 0:
        for n in pos:
            pos[n][0] = -pos[n][0]
    # [step 4]
    if downward < 0:
        for n in pos:
            pos[n][1] = -pos[n][1]
```
