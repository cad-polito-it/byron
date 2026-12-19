> This file is part of [**Byron v0.8**](https://pypi.org/project/byron/)\
> Copyright ©️ 2023-26 Giovanni Squillero and Alberto Tonda\
> SPDX-License-Identifier: [Apache-2.0](https://opensource.org/license/apache-2-0/)

# Individual.genome

Property of `Individual`, with a setter, defined in `src/byron/classes/individual.py`.

## Overview

The genome of the individual: a NetworkX `MultiDiGraph` whose `FRAMEWORK` edges form the structure tree and whose `LINK` edges are the references. Reading it returns the graph itself, which operators modify in place on clones; assigning a new graph also clears the fitness.

## Pseudocode

```text
get:
    return self._genome                   # (1)
set(new_genome):
    self._genome ← new_genome             # (2)
    self._fitness ← None                  # (2)
```

## Steps

1. The getter returns the graph itself, not a copy.
2. The setter replaces the graph without any check, and clears the fitness so that the individual must be evaluated again. The lineage and the age are kept.
