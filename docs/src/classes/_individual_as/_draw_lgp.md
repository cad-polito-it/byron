# _draw_lgp

Private function, defined in `src/byron/classes/_individual_as.py`, and bound as a method of `Individual`.

## Overview

Builds the Matplotlib figure of `as_lgp`, with `lgp_figure`, coloring the macros by the class of their element (`get_node_color_dict`) and labeling them with their `NodeView.safe_dump`. Since 20-Dec-2026 the drawing is in `lgp_figure`, which a genome read from a checkpoint can also use.

## Pseudocode

```text
texts ← {n: NodeView(n).safe_dump for each macro n of self.G}        # (1)
return lgp_figure(self.G, get_node_color_dict(self.G), texts, zoom)  # (2)
```

## Steps

1. Dump the text of each macro, selected with `select_nodes` (`kind=MACRO`, `NODE_ZERO` included).
2. Draw the genome, colored by class, and return the figure.
