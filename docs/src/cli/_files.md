# _files

Function, defined in `src/byron/cli.py`.

## Overview

Returns the file of each selected individual, as `(file, rank, individual, fitness)`. `name` is the whole name of each file, a template of `rank`, `id` and `generation`, and sets the type to `''`: a type given with it is ignored, with a warning. Without it, the name is `stem` (e.g. `individual_{rank:03d}_{id}`) with the type, or `default_type`, as extension (`go` and `.go` alike, none if empty). Fails on a malformed name, and if a file exists and `force` is False. Used by `export`.

## Pseudocode

```text
if name and type: warn that the type is ignored                         # (1)
name ← name or stem + '.' + (type or default_type), without the dot if empty  # (2)
files ← [directory / name.format(rank, id, generation)] or _fail        # (3)
if any file exists and not force: _fail                                 # (4)
return files                                                            # (5)
```

## Steps

1. Warn if both a name and a type are given: the type is ignored.
2. Build the name from the stem and the extension, unless one is given.
3. Fill in the name of each file; fail on a malformed template.
4. Refuse to overwrite existing files without `--force`.
5. Return the files with the rank, the individual and the fitness.
