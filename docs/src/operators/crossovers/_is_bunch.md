# _is_bunch

Private function, defined in `src/byron/operators/crossovers.py`.

## Overview

Tells whether a node of a genome is a bunch, of macros (`MacroBunch`) or of frames (`FrameBunch`). Used by `bunch_onepoint_crossover` to find the bunches it can recombine.

## Pseudocode

```text
return the selement of node is a MacroBunch or a FrameBunch                # (1)
```

## Steps

1. Check the class of the selement of the node.
