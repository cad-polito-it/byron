# Population.finalized_individuals

Property of `Population`, defined in `/src/byron/classes/population.py`.

## Overview

The `(index, individual)` pairs of the individuals that already have a fitness.

## Pseudocode

```text
return tuple((k, i) for (k, i) in enumerate(individuals) if i.finalized)  # (1)
```

## Steps

1. Return, as a tuple, the indexed individuals with a fitness.
