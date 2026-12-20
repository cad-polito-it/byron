# _draw_lgp

Private function, defined in `src/byron/classes/_individual_as.py`, and bound as a method of `Individual`.

## Overview

Builds the Matplotlib figure of `as_lgp`: the columns of macros given by `_lgp_columns`, side by side, chained by light-gray arrows, colored by class and labeled with their id and the first line of their text, and the references drawn as arrows, each in its own color. It returns the figure.

## Pseudocode

```text
assert matplotlib is available                                                       # (1)
columns, links ← self._lgp_columns()                                                 # (2)
pos[n] ← (column of n, −row of n)                                                    # (3)
fig ← figure(size from zoom, number of columns and longest column)                   # (4)
G ← DiGraph of the macros, chaining the consecutive macros of each column            # (5)
draw the edges of G in light gray, the macros colored by class, their ids            # (5)
label each macro, to its right, with the first line of its safe_dump (+ ' …')        # (6)
color each link with the palette, in turn                                            # (7)
group the links: forward or backward within a column, or across columns              # (7)
draw each group as arrows, with its own curvature                                    # (8)
return fig                                                                           # (9)
```

## Steps

1. In paranoia mode, check that Matplotlib is installed.
2. Get the columns of macros and the references between macros.
3. Place the columns from left to right and the macros of each column from top to bottom, one unit apart; no layout of NetworkX, and no `patch_pos`, is needed.
4. Size the figure from `zoom`, the number of columns and the length of the longest one.
5. Chain the consecutive macros of each column with light-gray arrows, the `FRAMEWORK` order, and draw the macros as circles, colored by class with `get_node_color_dict` and the `tab20` colormap, with their ids.
6. Label each macro, to its right, with the first line of `NodeView.safe_dump`, followed by an ellipsis if the text has more lines.
7. Give each reference a color, cycling over the palette of 7 that `_draw_forest` uses, and sort the references in three groups: forward within a column, backward within a column, and across columns.
8. Draw each group as colored arrows. The references within a column bulge to the left, away from the labels; the backward ones bulge further, so that they do not overlap a forward one between the same macros. The references across columns are slightly curved.
9. Return the figure.
