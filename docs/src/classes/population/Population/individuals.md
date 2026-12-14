# Population.individuals

Property of `Population`, defined in `/src/byron/classes/population.py`.

## Overview

The list of the individuals of the population, in their current order (best first after `sort`). It is the internal list, not a copy, so changes to it change the population.

## Pseudocode

```text
return self._individuals  # (1)
```

## Steps

1. Return the internal list.
