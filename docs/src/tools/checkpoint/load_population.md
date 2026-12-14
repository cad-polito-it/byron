# load_population

Function, defined in `/src/byron/tools/checkpoint.py`.

## Overview

Loads a population saved by `save_population` and returns the tuple `(population, generation)`. Several docstrings and guides pass the result directly to the EAs as if it were a population, which fails (known bug M11). Like any unpickling, it can execute arbitrary code: load only trusted files.

## Pseudocode

```text
filepath ← Path(filepath)                                  # (1)
try:
    population ← unpickle(filepath)                        # (2)
    if population is not a Population: raise TypeError     # (3)
    generation ← population.generation                     # (4)
    log info "Loaded population"                           # (4)
    return (population, generation)                        # (5)
on any exception e:
    log error;  raise e                                    # (6)
```

## Steps

1. Convert `filepath` to a `Path`.
2. Deserialize the object with the module chosen at import time (`dill` or `pickle`).
3. Raise `TypeError` if the object is not a `Population`.
4. Read its generation and log, at INFO level, the generation, the size and the path.
5. Return the population and its generation. The random generator is not restored, so the resumed run is not reproducible (known bug M10), and global counters restart (known bug L6).
6. On any error, log it at ERROR level and re-raise it.
