> This file is part of [**Byron v0.8**](https://pypi.org/project/byron/)\
> Copyright ©️ 2023-26 Giovanni Squillero and Alberto Tonda\
> SPDX-License-Identifier: [Apache-2.0](https://opensource.org/license/apache-2-0/)

# Individual._packed_roots

Static method of `Individual`, defined in `src/byron/classes/individual.py`.

## Overview

Returns the set of the roots of the packed trees of a genome, the targets of its frame parameters. `dump` leaves these trees out of the phenotype, since they are written inside the macros of the parameters.

## Pseudocode

```text
return {p.value | p frame parameter of G} − {None}                           # (1)
```

## Steps

1. Collect the targets of all the frame parameters (`ParameterFrameABC`) of the genome, without `None` for a parameter that has none yet. A tree shared by several parameters appears once.
