# _best

Function, defined in `src/byron/cli.py`.

## Overview

Returns the best fitness of a checkpoint, or None if it holds no individual or none has a fitness. Used by `list_checkpoints`.

## Pseudocode

```text
ranked ← _ranked(data.individuals)                 # (1)
return ranked[0].fitness if ranked else None       # (2)
```

## Steps

1. Rank the individuals.
2. Return the fitness of the first one, if any.
