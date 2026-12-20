# export

Function, the command `byron export`, defined in `src/byron/cli.py`.

## Overview

Saves the individuals of a checkpoint in a directory (the current one by default), created if needed, one file per individual, best first, with an `index.csv` that lists the file, rank, id, fitness, birth, age and operator of each. `--format`/`-f` says what to save: `src`, the phenotype (the default); `forest` or `lgp`, the image of the individual as `as_forest` and `as_lgp` draw it (`_draw`). A prefix is enough (`_format`): `-ff` is `--format forest`. By default the nodes are numbered in the order of the phenotype, as in the canonic form that the evaluators dump (`_canonic_ids`, `_renamed`), `n1`, `n2`…; `--no-normalize` keeps the saved ids. `--best N` saves the N best, `--id` the given individuals (repeatable; not with `--best`). The files are named `individual_{rank:03d}_{id}` (with `_forest` or `_lgp` for images) with the extension given by `--type`/`-t` (`txt`, or `png` for images; `go` and `.go` alike, `''` for none), or by `--name`, the whole name, a template of `rank`, `id` and `generation`, which sets the type to `''`. `--zoom`/`-z` scales the images. Existing files are not overwritten without `--force`, which has no short form since `-f` is the format. Since 20-Dec-2026 it replaces the commands `plot` and `plot-lgp`.

## Pseudocode

```text
path, data ← _load(checkpoint)                                        # (1)
selected ← _select(path, data, best, ids)                             # (2)
files ← _files(directory, …, stem and default type of the format)     # (3)
if src: phenotypes ← _phenotypes(path, data)                          # (4)
elif matplotlib is missing: _fail                                     # (4)
mkdir directory                                                       # (5)
for each (file, individual), with a progress bar:                     # (6)
    ids ← _canonic_ids(individual) if normalize else the saved ids    # (6)
    src: write _renamed(phenotype, ids), or the phenotype as saved    # (7)
    forest, lgp: _draw(format, data, individual, ids, file, zoom)     # (7)
write index.csv; log info "Saved"                                     # (8)
```

## Steps

1. Load the checkpoint.
2. Select the individuals, ranked best first: all, the `--best` ones or those of `--id` (`_select`).
3. Name their files (`_files`): `individual_{rank:03d}_{id}` with the type, `txt` by default, for `src`; `individual_{rank:03d}_{id}_<format>` with the type, `png` by default, for images; or by `--name`. Refuse to overwrite existing files without `--force`.
4. For `src`, get the phenotypes from the checkpoint, failing if it holds none; for images, fail without Matplotlib.
5. Create the directory.
6. For each individual, number its nodes: canonic by default, as saved with `--no-normalize`.
7. Write the phenotype with the nodes renamed, or draw the image.
8. Write the index and log what was saved.
