# _draw_forest

Private function, defined in `src/byron/classes/_individual_as.py`, and bound as a method of `Individual`.

## Overview

Builds the Matplotlib figure of `as_forest`, with `forest_figure`, coloring the nodes by the class of their element (`get_node_color_dict`). Since 20-Dec-2026 the drawing is in `forest_figure`, which a genome read from a checkpoint can also use.

## Pseudocode

```text
assert self.structure_tree is an arborescence                          # (1)
return forest_figure(self.G, get_node_color_dict(self.G), zoom)        # (2)
```

## Steps

1. In paranoia mode, check that the structure tree is a tree.
2. Draw the genome, colored by class, and return the figure.
