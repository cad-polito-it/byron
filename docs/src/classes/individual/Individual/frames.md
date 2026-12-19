> This file is part of [**Byron v0.8**](https://pypi.org/project/byron/)\
> Copyright ©️ 2023-26 Giovanni Squillero and Alberto Tonda\
> SPDX-License-Identifier: [Apache-2.0](https://opensource.org/license/apache-2-0/)

# Individual.frames

Property of `Individual`, defined in `src/byron/classes/individual.py`.

## Overview

Returns the frame instances (selements) of all the `FRAME` nodes of the genome, in graph order.

## Pseudocode

```text
return [G.nodes[n]._selement for n in G if G.nodes[n]._type = FRAME]  # (1)
```

## Steps

1. Return, as a list, the selement of every node whose `_type` is `FRAME`.
