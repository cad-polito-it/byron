# save_individuals

Function, defined in `/src/byron/tools/checkpoint.py`.

## Overview

Saves some individuals of a population, with metadata, to a file with `pickle` (or `dill`). The individuals are chosen by `indices`, or else the first `top_n` (the best ones if the population is sorted), or else all. The file holds a dictionary that `load_individuals` reads back.

## Pseudocode

```text
filepath ← Path(filepath)                                                 # (1)
try:
    if indices is not None: inds ← [population[i] for i in indices]       # (2)
    else if top_n is not None: inds ← population.individuals[:top_n]      # (2)
    else: inds ← population.individuals                                   # (2)
    data ← {individuals: inds, generation, top_frame,                     # (3)
            population_extra_parameters, num_saved: len(inds),            # (3)
            total_population_size: len(population)}                       # (3)
    create the parent directories;  dump data to filepath                 # (4)
    log info                                                              # (5)
on any exception e:
    log error;  raise e                                                   # (6)
```

## Steps

1. Convert `filepath` to a `Path`.
2. Choose the individuals: by position with `indices` (which wins over `top_n`), the first `top_n` of the population's list, or all of them. The list is not sorted here.
3. Build a dictionary with the individuals, the generation, the top frame, the population's extra parameters, the number of saved individuals and the size of the population.
4. Create the parent directories and serialize the dictionary with the highest protocol.
5. Log, at INFO level, how many individuals were saved, the generation and the path.
6. On any error, log it at ERROR level and re-raise it.
