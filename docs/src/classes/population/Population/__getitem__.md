# Population.__getitem__

Method of `Population`, defined in `/src/byron/classes/population.py`.

## Overview

Indexes the population like its list of individuals: `population[0]` is the first individual (the best after `sort`), and slices return lists.

## Pseudocode

```text
return self._individuals[item]  # (1)
```

## Steps

1. Index the internal list.
