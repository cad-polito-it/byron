# _strip_phenotypes

Private function, defined in `src/byron/ea/checkpoint.py`.

## Overview

Removes, in place, the `phenotype` key of each individual from the data of `Population.to_json`. The phenotypes are there for the reader only, and `from_json` ignores them; dropping them makes the file smaller. Used by `save_checkpoint` and `save_individuals` when `phenotypes=False`.

## Pseudocode

```text
data.individuals ← [i without key 'phenotype' for i in data.individuals]   # (1)
```

## Steps

1. Replace the list of individuals with copies of their dictionaries without the `phenotype` key.
