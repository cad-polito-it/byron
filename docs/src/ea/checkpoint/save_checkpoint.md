# save_checkpoint

Function, defined in `/src/byron/ea/checkpoint.py`.

## Overview

Saves the status of a population and of its run as a JSON checkpoint (gzip-compressed if the name ends with `.gz`), under the given name or `byron-status.json`. With `phenotypes=False`, the phenotypes added for the reader are left out, making the file smaller. Parts of the population that cannot be serialized raise `SerializationError`.

## Pseudocode

```text
filename ← filename or population.DEFAULT_FILENAME                                 # (1)
if phenotypes: population.save_json(filename)                                      # (2)
else:                                                                              # (3)
    data ← population.to_json()                                                    # (3)
    remove 'phenotype' from every individual of data                               # (3)
    population.save_status(filename, data)                                         # (3)
log info "Saved population"                                                        # (4)
```

## Steps

1. Default the file name to `byron-status.json`.
2. With phenotypes, save the population through `Jsonable.save_json`.
3. Without them, serialize the population, drop the `phenotype` key of each individual (they are still computed), and write the data with `save_status`.
4. Log, at INFO level, the generation, the size and the file name.
