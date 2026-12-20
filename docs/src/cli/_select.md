# _select

Function, defined in `src/byron/cli.py`.

## Overview

Returns the individuals of a checkpoint asked for on the command line, as `(rank, individual, fitness)`, ranked best first and numbered from 1: all of them, the `best` ones, or those with the given `ids`. Fails if both `best` and `ids` are given, or if an id is not in the checkpoint. Used by `export`.

## Pseudocode

```text
if best and ids: _fail                                         # (1)
ranked ← [(rank, i, f) for rank, (i, f) in _ranked(individuals)]  # (2)
if ids: fail on missing ids; return those with an id in ids     # (3)
return ranked, or its first best                                # (4)
```

## Steps

1. Refuse `--best` and `--id` together.
2. Rank the individuals, best first, numbering them from 1.
3. Keep the individuals with the given ids, failing on an id that is not there.
4. Otherwise keep all of them, or the `best` first ones.
