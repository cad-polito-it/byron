# _join

Private function, defined in `src/byron/operators/macro_bunch_xovers.py`.

## Overview

Builds a plan from segments of the two bunches: each segment `(parent, start, end)` adds the macros of the bunch of parent 0 or 1 from `start` to `end`, the latter excluded, as `(parent, index)`. Used by all the genetic operators of `src/byron/operators/macro_bunch_xovers.py` (`macro_bunch_*`), through the draws of the one-cut and two-cut crossovers.

## Pseudocode

```text
return [(parent, i) for (parent, start, end) in segments    # (1)
                    for i in range(start, end)]             # (1)
```

## Steps

1. Concatenate the segments, in order.
