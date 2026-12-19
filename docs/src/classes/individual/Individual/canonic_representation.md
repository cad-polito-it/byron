> This file is part of [**Byron v0.8**](https://pypi.org/project/byron/)\
> Copyright ©️ 2023-26 Giovanni Squillero and Alberto Tonda\
> SPDX-License-Identifier: [Apache-2.0](https://opensource.org/license/apache-2-0/)

# Individual.canonic_representation

Property of `Individual`, defined in `src/byron/classes/individual.py`.

## Overview

Returns a clone of the individual whose nodes are numbered `0, 1, 2, …` in the order of the phenotype, so that dumps show stable labels independent of the global node counter. Populations dump individuals through it, which clones every individual once per dump (L30).

## Pseudocode

```text
I ← self.clone                                        # (1)
I._genome ← Node.relabel_to_canonic_form(I._genome)   # (2)
return I                                              # (3)
```

## Steps

1. Clone the individual (new id, fresh node ids).
2. Replace the genome of the clone with a copy relabeled to consecutive ids, with the structural parameters re-fastened to it.
3. Return the clone.
