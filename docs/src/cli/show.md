# show

Function, the command `byron show`, defined in `src/byron/cli.py`.

## Overview

Shows a checkpoint (by default the latest one in the current directory, see `_resolve`): its file, generation, size and version of Byron, then a table of its best individuals, ranked by fitness, with the id, the fitness, the birth, the age, the operator that made it and the number of lines of its phenotype. `--top`/`-n` gives how many (10; 0 for all).

## Pseudocode

```text
path, data ← _load(checkpoint)                                  # (1)
print path, generation, size, Byron version                     # (2)
for rank, (i, f) in _ranked(data.individuals)[:top]:            # (3)
    add row: rank, id, f, birth, age, operator, lines           # (3)
print table                                                     # (4)
```

## Steps

1. Load the checkpoint.
2. Print its header.
3. Rank the individuals and add the first `top` to a table.
4. Print the table.
