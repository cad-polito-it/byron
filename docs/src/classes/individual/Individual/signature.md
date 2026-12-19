> This file is part of [**Byron v0.8**](https://pypi.org/project/byron/)\
> Copyright ©️ 2023-26 Giovanni Squillero and Alberto Tonda\
> SPDX-License-Identifier: [Apache-2.0](https://opensource.org/license/apache-2-0/)

# Individual.signature

Property of `Individual`, defined in `src/byron/classes/individual.py`.

## Overview

The digest of the signature of the grammar the individual was built for, recorded in the genome at creation. Populations and checkpoints compare it to refuse individuals of a different grammar.

## Pseudocode

```text
return self._genome.graph[ATTRIBUTE_SIGNATURE]  # (1)
```

## Steps

1. Return the digest stored in the graph attributes.
