# _phenotypes

Function, defined in `src/byron/cli.py`.

## Overview

Returns the phenotype of each individual of a checkpoint, by id. Every checkpoint holds them, in the population part, so the command line needs no grammar; a file without them was written by an older Byron, whose `save_checkpoint` could leave them out, and is refused, with a hint to load it and save it again.

## Pseudocode

```text
if some individual has no phenotype: _fail("holds no phenotypes")   # (1)
return {i.id: i.phenotype for i in data.individuals}                # (2)
```

## Steps

1. Fail if a phenotype is missing.
2. Return the saved phenotypes, by id.
