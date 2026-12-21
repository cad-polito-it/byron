# _size

Private function, defined in `src/byron/operators/macro_bunch_xovers.py`.

## Overview

Returns the least and the greatest number of macros that a bunch may hold, both legal. `SIZE` is a half-open range, so the greatest is `SIZE[1] − 1`. Used by all the genetic operators of `src/byron/operators/macro_bunch_xovers.py` (`macro_bunch_*`), through `_crossover` and `_choose_pair`.

## Pseudocode

```text
return SIZE[0], SIZE[1] − 1   (the SIZE of the element of the bunch)    # (1)
```

## Steps

1. Read the `SIZE` of the class of the bunch, and close the range.
