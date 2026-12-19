> This file is part of [**Byron v0.8**](https://pypi.org/project/byron/)\
> Copyright ©️ 2023-26 Giovanni Squillero and Alberto Tonda\
> SPDX-License-Identifier: [Apache-2.0](https://opensource.org/license/apache-2-0/)

# Individual.nx_nodes

Property of `Individual`, defined in `src/byron/classes/individual.py`.

## Overview

The NetworkX node view of the genome (`G.nodes`), which can be iterated or indexed to read node attributes.

## Pseudocode

```text
return self._genome.nodes  # (1)
```

## Steps

1. Return the node view of the genome.
