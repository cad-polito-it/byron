# load_individuals

Function, defined in `src/byron/ea/checkpoint.py`.

## Overview

Loads the individuals of a file written by `save_individuals`, or of any checkpoint, and returns them as a list, without touching the random generator or the operator statistics. The grammar must be built again, by the same code, before loading; individuals that cannot be rebuilt with it are dropped with a warning (see `Population.from_json`).

## Pseudocode

```text
P ← load_checkpoint(filename, top_frame, restore_state = False)             # (1)
return P.individuals                                                        # (2)
```

## Steps

1. Load the file into a new population with `load_checkpoint`, leaving the state of the run alone; the global counters still move past the loaded ids.
2. Return the individuals, in the order they were saved, with their fitness, age and lineage.
