> This file is part of [**Byron v0.8**](https://pypi.org/project/byron/)\
> Copyright ©️ 2023-26 Giovanni Squillero and Alberto Tonda\
> SPDX-License-Identifier: [Apache-2.0](https://opensource.org/license/apache-2-0/)

# as_forest

Function, defined in `src/byron/classes/_individual_as.py`, and bound as a method of `Individual`.

## Overview

Draws the structure tree of an individual with Matplotlib, as a layered tree: frames as squares, macros as circles, colored by class, with the references drawn as colored arrows. Without `filename` the figure is only built (and shown by Jupyter); with `filename` it is saved with `savefig`, whose format follows the extension, and closed. The drawing uses the canonic representation, so nodes are numbered from 0.

## Pseudocode

```text
if filename:                                                  # (1)
    fig ← self.canonic_representation._draw_forest(zoom)      # (1)
    fig.savefig(filename, bbox_inches = 'tight', **kwargs)    # (1)
    plt.close()                                               # (1)
else:
    self.canonic_representation._draw_forest(zoom)            # (2)
```

## Steps

1. With a file name, build the figure from the canonic representation (a relabeled clone), save it with a tight bounding box and the extra keyword arguments, and close the current figure.
2. Otherwise, just build the figure; it is displayed by the notebook or by a later `plt.show()`. Nothing is returned. The docstring mentions a `figsize` argument that does not exist: the size is computed from `zoom`.
