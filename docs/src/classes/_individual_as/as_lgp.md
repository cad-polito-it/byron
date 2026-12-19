> This file is part of [**Byron v0.8**](https://pypi.org/project/byron/)\
> Copyright ©️ 2023-26 Giovanni Squillero and Alberto Tonda\
> SPDX-License-Identifier: [Apache-2.0](https://opensource.org/license/apache-2-0/)

# as_lgp

Function, defined in `src/byron/classes/_individual_as.py`, and bound as a method of `Individual`.

## Overview

Draws an individual as a Linear Genetic Programming genome: only the macros, each subtree of `NODE_ZERO` as a vertical sequence, labeled with the first line of their text, with local references (within a sequence) and global references (across sequences) as colored arrows. Without `filename` the figure is only built; with `filename` it is saved and closed. The drawing uses the canonic representation.

## Pseudocode

```text
if filename:                                                      # (1)
    fig ← self.canonic_representation._draw_multipartite(zoom)    # (1)
    fig.savefig(filename, bbox_inches = 'tight', **kwargs)        # (1)
    plt.close()                                                   # (1)
else:
    self.canonic_representation._draw_multipartite(zoom)          # (2)
```

## Steps

1. With a file name, build the figure from the canonic representation, save it with a tight bounding box and the extra keyword arguments, and close the current figure.
2. Otherwise, just build the figure. Nothing is returned.
