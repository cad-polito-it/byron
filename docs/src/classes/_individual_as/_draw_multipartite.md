> This file is part of [**Byron v0.8**](https://pypi.org/project/byron/)\
> Copyright ©️ 2023-26 Giovanni Squillero and Alberto Tonda\
> SPDX-License-Identifier: [Apache-2.0](https://opensource.org/license/apache-2-0/)

# _draw_multipartite

Private function, defined in `src/byron/classes/_individual_as.py`, and bound as a method of `Individual`.

## Overview

Builds the Matplotlib figure of `as_lgp`: one vertical sequence of macros for each subtree of `NODE_ZERO`, in depth-first order, with the head of each sequence highlighted, macros labeled with the first line of their text, and references drawn as colored arrows. It returns the figure.

## Pseudocode

```text
assert matplotlib is available                                                      # (1)
T ← copy of self.structure_tree;  extra_heads ← []                                  # (2)
for each child c of NODE_ZERO whose element has FORCED_PARENT F:                    # (2)
    if c is a MACRO: extra_heads += [c]                                             # (2)
    move c under the first node whose element class is F                            # (2)
G ← DiGraph();  subs ← []                                                           # (3)
for (s, h) in enumerate(children of NODE_ZERO in T):                                # (3)
    nodes ← macros in dfs_preorder(T, h);  subs += [nodes]                          # (3)
    add nodes to G, chained in order, with subset s                                 # (3)
pos ← multipartite_layout(G);  patch_pos(self.structure_tree, pos)                  # (4)
fig ← figure(size from zoom, number and length of the sequences)                    # (4)
draw the first head in gold, the other heads in yellow, then all the macros         # (5)
label each macro with the first line of its safe_dump (+ ' …' if longer)            # (6)
draw the LINK edges within a sequence as curved arrows                              # (7)
draw the LINK edges between sequences as arrows                                     # (8)
return fig                                                                          # (9)
```

## Steps

1. In paranoia mode, check that Matplotlib is installed.
2. Copy the structure tree and, as `Individual.dump` does, move the subtrees of `NODE_ZERO` with a `FORCED_PARENT` under their forced parent; forced macros are remembered as extra heads.
3. For each remaining child of `NODE_ZERO`, collect the macros of its subtree in depth-first preorder, chain them with edges, and assign them to a layer of the layout.
4. Lay out the sequences side by side, orient the layout with `patch_pos`, and size the figure from `zoom`, the number of sequences and the longest one.
5. Draw the first head larger and in gold, the other heads in yellow, then all the macros colored by class, with their ids and the chaining edges as dotted lines.
6. Label each macro, to its right, with the first line of `NodeView.safe_dump`, followed by an ellipsis if the text has more lines.
7. Replace the edges with the references whose source and target are macros of the same sequence, and draw them as curved colored arrows.
8. Replace them with the references that cross two sequences, and draw them as colored arrows.
9. Tighten the layout and return the figure.
