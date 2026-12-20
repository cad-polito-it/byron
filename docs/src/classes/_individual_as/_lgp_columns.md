# _lgp_columns

Private function, defined in `src/byron/classes/_individual_as.py`, and bound as a method of `Individual`.

## Overview

Returns what `as_lgp` draws, without drawing it: the columns of macros, one for each tree hung from `NODE_ZERO`, and the references between macros, computed on the genome by `_genome_lgp_columns`. It needs no Matplotlib.

## Pseudocode

```text
return _genome_lgp_columns(self.G)   # (1)
```

## Steps

1. Compute the columns and the references of the genome.
