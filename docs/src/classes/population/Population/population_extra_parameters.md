# Population.population_extra_parameters

Property of `Population`, defined in `/src/byron/classes/population.py`.

## Overview

The extra parameters and options used to dump the individuals of the population, as a shallow copy, so that the caller cannot change them.

## Pseudocode

```text
return copy(self._population_extra_parameters)  # (1)
```

## Steps

1. Return a shallow copy of the dictionary.
