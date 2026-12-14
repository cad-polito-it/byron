# Individual.G

Property of `Individual`, defined in `/src/byron/classes/individual.py`.

## Overview

A short alias of `genome`: the NetworkX `MultiDiGraph` of the individual. A `TODO` suggests deprecating it.

## Pseudocode

```text
return self._genome  # (1)
```

## Steps

1. Return the genome graph itself, not a copy.
