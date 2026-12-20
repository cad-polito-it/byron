# _ranked

Function, defined in `src/byron/cli.py`.

## Overview

Returns the individuals of a checkpoint, as saved, each with its fitness rebuilt by `fitness_from_json`, sorted best first with `_compare`. The sort is stable, so equal fitnesses keep the order of the checkpoint.

## Pseudocode

```text
pairs ← [(i, fitness_from_json(i.fitness)) for i in individuals]  # (1)
return pairs sorted by _compare on the fitness                     # (2)
```

## Steps

1. Rebuild the fitness of each individual.
2. Sort them, best first.
