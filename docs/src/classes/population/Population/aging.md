# Population.aging

Method of `Population`, defined in `src/byron/classes/population.py`.

## Overview

Increases by `step` the apparent age of the individuals of the population, except the first `num_heroes`, which do not age (the heroes, if the population is sorted).

## Pseudocode

```text
for i in self._individuals[num_heroes:]: i.aging(step)  # (1)
```

## Steps

1. Age every individual from position `num_heroes` on; with `num_heroes` `None`, all of them.
