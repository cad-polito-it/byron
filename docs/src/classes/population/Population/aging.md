# Population.aging

Method of `Population`, defined in `/src/byron/classes/population.py`.

## Overview

Increases by `step` the apparent age of the individuals of the population, except the first `top_n`, which do not age (an elite, if the population is sorted).

## Pseudocode

```text
for i in self._individuals[top_n:]: i.aging(step)  # (1)
```

## Steps

1. Age every individual from position `top_n` on; with `top_n` `None`, all of them.
