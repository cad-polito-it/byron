# as_lgp

Function, defined in `src/byron/classes/_individual_as.py`, and bound as a method of `Individual`.

## Overview

Draws an individual with Matplotlib as a Linear Genetic Programming genome: one column for each tree hung from `NODE_ZERO`, holding its macros in the order of the phenotype, chained by light-gray arrows (the `FRAMEWORK` order), with the references (`LINK` edges) drawn as colored arrows; a reference to a frame points to the first macro of the frame. Without `filename` the figure is only built (and shown by Jupyter); with `filename` it is saved with `savefig`, whose format follows the extension, and closed. The drawing uses the canonic representation, so nodes are numbered in the order of the phenotype. It replaced the old drawing, which had known bugs, on 20-Dec-2026.

## Pseudocode

```text
if filename:                                                  # (1)
    fig ← self.canonic_representation._draw_lgp(zoom)         # (1)
    fig.savefig(filename, bbox_inches = 'tight', **kwargs)    # (1)
    plt.close()                                               # (1)
else:
    self.canonic_representation._draw_lgp(zoom)              # (2)
```

## Steps

1. With a file name, build the figure from the canonic representation (a relabeled clone), save it with a tight bounding box and the extra keyword arguments, and close the current figure.
2. Otherwise, just build the figure; it is displayed by the notebook or by a later `plt.show()`. Nothing is returned.
