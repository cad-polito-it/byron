> This file is part of [**Byron v0.8**](https://pypi.org/project/byron/)\
> Copyright ©️ 2023-26 Giovanni Squillero and Alberto Tonda\
> SPDX-License-Identifier: [Apache-2.0](https://opensource.org/license/apache-2-0/)

# _draw_forest

Private function, defined in `src/byron/classes/_individual_as.py`, and bound as a method of `Individual`.

## Overview

Builds the Matplotlib figure of `as_forest`: the structure tree laid out in horizontal layers by depth, with frames and macros drawn differently, and references drawn as arrows, curved between nodes of the same depth and straight otherwise. It returns the figure.

## Pseudocode

```text
assert matplotlib is available                                                      # (1)
T ← copy of self.structure_tree                                                     # (2)
for n in T: T.nodes[n].depth ← len(shortest_path(T, 0, n))                          # (2)
height ← max depth;  width ← number of macros                                       # (3)
fig ← figure(size from zoom, width and height)                                      # (3)
remove node 0 from T                                                                # (4)
pos ← multipartite_layout(T, subset_key = depth, align = horizontal)                # (4)
patch_pos(self.structure_tree, pos)                                                 # (4)
draw FRAMEWORK edges as dotted gray arrows                                          # (5)
draw macros as circles and frames as squares, colored by class;  draw labels        # (5)
replace the edges of T with the LINK edges between distinct nodes of equal depth    # (6)
draw them as curved colored arrows                                                  # (6)
replace the edges of T with the LINK edges between nodes of different depth         # (7)
draw them as straight colored arrows                                                # (7)
return fig                                                                          # (8)
```

## Steps

1. In paranoia mode, check that Matplotlib is installed.
2. Copy the structure tree and annotate each node with its depth, the number of nodes on the path from `NODE_ZERO`.
3. Size the figure from the depth and the number of macros, scaled by `zoom`.
4. Remove `NODE_ZERO`, compute a layered layout with one horizontal layer per depth, and orient it with `patch_pos`.
5. Draw the tree edges, the macros (circles, `tab20` colormap) and the frames (squares, `Pastel1` colormap), colored by class with `get_node_color_dict`, and the node labels.
6. Replace the edges with the references between different nodes at the same depth, and draw them as arcs with colors cycling over a palette of 7.
7. Replace them with the references between nodes at different depths, and draw them as straight arrows. Self-references are drawn by neither step.
8. Remove the frame box and return the figure.
