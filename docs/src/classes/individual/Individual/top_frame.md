> This file is part of [**Byron v0.8**](https://pypi.org/project/byron/)\
> Copyright ©️ 2023-26 Giovanni Squillero and Alberto Tonda\
> SPDX-License-Identifier: [Apache-2.0](https://opensource.org/license/apache-2-0/)

# Individual.top_frame

Property of `Individual`, defined in `src/byron/classes/individual.py`.

## Overview

The top frame of the grammar of the individual, stored as the graph attribute `top_frame` of its genome.

## Pseudocode

```text
return self._genome.graph.top_frame  # (1)
```

## Steps

1. Return the graph attribute; a genome adopted without it raises `KeyError`.
