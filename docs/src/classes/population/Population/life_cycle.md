# Population.life_cycle

Method of `Population`, defined in `src/byron/classes/population.py`.

## Overview

Ages the population by `step` and removes the individuals older than `lifespan`, sparing the first `top_n`. The EAs call it after creating the offspring but before evaluating them, so some offspring are evaluated after their parents are gone; the fitness setter skips them.

## Pseudocode

```text
self.aging(step, top_n)                          # (1)
self −= self.get_elders(lifespan, top_n)         # (2)
```

## Steps

1. Age every individual except the first `top_n`.
2. Remove those whose apparent age now exceeds `lifespan`.
