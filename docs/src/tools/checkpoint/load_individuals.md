# load_individuals

Function, defined in `/src/byron/tools/checkpoint.py`.

## Overview

Loads the dictionary written by `save_individuals`: the individuals and the metadata needed to rebuild a population (`generation`, `top_frame`, `population_extra_parameters`, `num_saved`, `total_population_size`). It does not build a population; the caller must create one and add the individuals. Load only trusted files.

## Pseudocode

```text
filepath ← Path(filepath)                                         # (1)
try:
    data ← unpickle(filepath)                                     # (2)
    if data is not a dict or 'individuals' ∉ data: raise ValueError  # (3)
    log info                                                      # (4)
    return data                                                   # (5)
on any exception e:
    log error;  raise e                                           # (6)
```

## Steps

1. Convert `filepath` to a `Path`.
2. Deserialize the content with `dill` or `pickle`.
3. Raise `ValueError` if it is not a dictionary with an `individuals` key.
4. Log, at INFO level, the number of individuals, their generation and the path; a dictionary without `num_saved` or `generation` raises `KeyError` here.
5. Return the dictionary.
6. On any error, log it at ERROR level and re-raise it.
