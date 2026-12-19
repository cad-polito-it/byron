> This file is part of [**Byron v0.8**](https://pypi.org/project/byron/)\
> Copyright ©️ 2023-26 Giovanni Squillero and Alberto Tonda\
> SPDX-License-Identifier: [Apache-2.0](https://opensource.org/license/apache-2-0/)

# Individual.macros

Property of `Individual`, defined in `src/byron/classes/individual.py`.

## Overview

Returns the macro instances (selements) of all the `MACRO` nodes of the genome, including the `MacroZero` of `NODE_ZERO`, in graph order, which the docstring calls "unreliable".

## Pseudocode

```text
return [G.nodes[n]._selement for n in G if G.nodes[n]._type = MACRO]  # (1)
```

## Steps

1. Return, as a list, the selement of every node whose `_type` is `MACRO`.
