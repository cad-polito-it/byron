# _renamed

Function, defined in `src/byron/cli.py`.

## Overview

Returns a phenotype with its nodes renamed by `ids`, e.g. `n92780` to `n4`. The dump names a node `n` and its id; only the names of the nodes of the individual are changed, in one pass, so a new name is never renamed again. `export` uses it to normalize the phenotypes saved in a checkpoint.

## Pseudocode

```text
return re.sub(r'\bn(\d+)\b', 'n' + ids[id] if id ∈ ids else unchanged, text)   # (1)
```

## Steps

1. Replace each whole word `n<digits>` that names a node of the individual with its new name.
