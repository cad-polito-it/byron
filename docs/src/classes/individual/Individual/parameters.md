> This file is part of [**Byron v0.8**](https://pypi.org/project/byron/)\
> Copyright ©️ 2023-26 Giovanni Squillero and Alberto Tonda\
> SPDX-License-Identifier: [Apache-2.0](https://opensource.org/license/apache-2-0/)

# Individual.parameters

Property of `Individual`, defined in `src/byron/classes/individual.py`.

## Overview

Returns all the parameter instances stored in the nodes of the genome, in graph order. Mutations pick from it the parameter to mutate.

## Pseudocode

```text
return [p for n in G for p in values(G.nodes[n]) if p is a ParameterABC]  # (1)
```

## Steps

1. Scan the attributes of every node and return, as a list, those that are `ParameterABC` instances.
