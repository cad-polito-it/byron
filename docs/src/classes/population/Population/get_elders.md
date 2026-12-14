# Population.get_elders

Method of `Population`, defined in `/src/byron/classes/population.py`.

## Overview

Returns the individuals whose apparent age exceeds `lifespan`, excluding the first `top_n`, which never die of old age.

## Pseudocode

```text
return [i ∈ self._individuals[top_n:] | i.age.apparent_age > lifespan]  # (1)
```

## Steps

1. Return, from position `top_n` on (all with `None`), the individuals older than `lifespan`.
