# list_checkpoints

Function, the command `byron list`, defined in `src/byron/cli.py`.

## Overview

Lists the checkpoints in a directory (by default the current one), or in its subdirectories too with `--recursive`/`-r`, most recently modified first: a Rich table with the file, the generation, the number of individuals, the best fitness, the version of Byron that saved it, and the time of the last change. Files that are not checkpoints (`_read`) are skipped. Fails if the directory does not exist.

## Pseudocode

```text
if directory is not a directory: _fail                                # (1)
found ← [(p, _read(p)) for p in the files, recursively if asked,      # (2)
         if _read(p) is not None]                                     # (2)
if found = ∅: log info "No checkpoints"; return                       # (3)
sort found by modification time, newest first                         # (4)
table ← File (never cut), Gen, Size, Best, Byron, Modified            # (5)
for each (p, data): add row with p, generation, size, _best(data), …  # (5)
print table                                                           # (6)
```

## Steps

1. Fail if the directory does not exist.
2. Read every file of the directory, or of the tree, and keep the checkpoints.
3. Say so if there are none.
4. Put the most recent first.
5. Build the table; the file names are never shortened, the other columns shrink to fit the terminal.
6. Print it on Byron's console.
