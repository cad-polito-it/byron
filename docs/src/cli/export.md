# export

Function, the command `byron export`, defined in `src/byron/cli.py`.

## Overview

Saves the individuals of a checkpoint in a directory, created if needed, one phenotype per file, best first, with an `index.csv` that lists the file, rank, id, fitness, birth, age and operator of each. `--best N` saves the N best, `--id` the given individuals (repeatable; not with `--best`). By default the files are named `individual_{rank:03d}_{id}` with the extension given by `--type`/`-t` (`txt`; `go` and `.go` alike, `''` for none). `--name` is instead the whole name of each file, a template of `rank`, `id` and `generation`, and sets the type to `''`: a type given with it is ignored, with a warning. The phenotypes come from the checkpoint (`_phenotypes`). Existing files are not overwritten without `--force`.

## Pseudocode

```text
if best and ids: _fail                                              # (1)
path, data ← _load(checkpoint)                                      # (2)
ranked ← enumerate(_ranked(data.individuals), start=1)              # (3)
if ids: fail on missing ids; keep only ids                          # (4)
elif best: keep the first best                                      # (4)
texts ← _phenotypes(path, data)                                    # (5)
if name and type: warn that the type is ignored                     # (6)
name ← name or 'individual_{rank:03d}_{id}' + '.' + (type or 'txt') # (6)
files ← [directory / name.format(rank, id, generation)]             # (6)
if any file exists and not force: _fail                             # (7)
mkdir directory; write each text in its file                        # (8)
write index.csv; log info "Saved"                                   # (9)
```

## Steps

1. Refuse `--best` and `--id` together.
2. Load the checkpoint.
3. Rank its individuals, best first, numbering them from 1.
4. Keep the requested individuals, failing on an id that is not there, or the best ones.
5. Get their phenotypes from the checkpoint, failing if it holds none.
6. Name their files: by `--name`, which sets the type to `''`, or by default with the type as extension (without its leading dots, none if empty); fail on a malformed template.
7. Refuse to overwrite existing files without `--force`.
8. Create the directory and write the phenotypes.
9. Write the index and log what was saved.
