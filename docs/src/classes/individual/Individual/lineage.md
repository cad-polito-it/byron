# Individual.lineage

Property of `Individual`, defined in `src/byron/classes/individual.py`.

## Overview

The lineage of the individual: the operator that created it, its parents, as weak proxies, and the `Brood` it shares with the other offspring of the same call, which lets the call count one success or failure at most. It is `None` for an individual built by hand, set by the genetic operator wrapper for offspring, and `Lineage(None, (parent,))` for a bare clone.

## Pseudocode

```text
return self._lineage  # (1)
```

## Steps

1. Return `_lineage`.
