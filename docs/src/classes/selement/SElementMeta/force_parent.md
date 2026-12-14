# SElementMeta.force_parent

Method of `SElementMeta`, defined in `/src/byron/classes/selement.py`.

## Overview

Declares that subtrees of this element class hung from `NODE_ZERO` (e.g., subroutines created by a global reference) must be printed under the first node of class `parent`, instead of at the top level. `Individual.dump` and the LGP plot honor it.

## Pseudocode

```text
cls.FORCED_PARENT ← parent  # (1)
```

## Steps

1. Store `parent` in the class attribute `FORCED_PARENT`. It is compared with the classes of the nodes with `==`, so a class or its id string both work.
