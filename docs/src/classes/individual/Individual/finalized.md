# Individual.finalized

Property of `Individual`, defined in `/src/byron/classes/individual.py`.

## Overview

Tells whether the individual has been evaluated, i.e., it has a fitness. A finalized individual must not be modified: operators work on clones.

## Pseudocode

```text
return self._fitness is not None  # (1)
```

## Steps

1. Return whether a fitness has been set.
