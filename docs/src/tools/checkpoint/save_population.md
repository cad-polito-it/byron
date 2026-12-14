# save_population

Function, defined in `/src/byron/tools/checkpoint.py`.

## Overview

Saves a whole `Population` (individuals, genomes, fitness values, generation, extra parameters, operators) to a file with `pickle`, or with `dill` when it is installed. The parent directories are created if needed. The generated frame, macro and parameter classes cannot be pickled with the standard module, so in practice it fails without `dill` (known bug H2).

## Pseudocode

```text
filepath ← Path(filepath)                                  # (1)
try:
    create the parent directories of filepath              # (2)
    dump population to filepath, highest protocol          # (3)
    log info "Saved population"                            # (4)
on any exception e:
    log error;  raise e                                    # (5)
```

## Steps

1. Convert `filepath` to a `Path`.
2. Create its parent directories, if missing.
3. Serialize the population with the module chosen at import time (`dill` if importable, else `pickle`), using the highest pickle protocol.
4. Log, at INFO level, the generation, the number of individuals and the path.
5. On any error, log it at ERROR level and re-raise it.
