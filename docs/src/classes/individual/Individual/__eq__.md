> This file is part of [**Byron v0.8**](https://pypi.org/project/byron/)\
> Copyright ©️ 2023-26 Giovanni Squillero and Alberto Tonda\
> SPDX-License-Identifier: [Apache-2.0](https://opensource.org/license/apache-2-0/)

# Individual.__eq__

Method of `Individual`, defined in `src/byron/classes/individual.py`.

## Overview

Two individuals are equal if they have the same type, equal fitness, and isomorphic genomes with equal node and edge attributes. Node attributes include the selement instances, which compare by identity, so in practice an individual is equal only to itself, at the cost of an isomorphism test; this makes removing individuals from a population slow (known bug L5).

## Pseudocode

```text
return type(self) = type(other)                                             # (1)
   and self._fitness = other._fitness                                       # (2)
   and is_isomorphic(self._genome, other._genome,                           # (3)
                     node_match = (=), edge_match = (=))                    # (3)
```

## Steps

1. Compare the exact types.
2. Compare the fitness values (`None` for individuals not yet evaluated); fitness classes may require the same type and raise otherwise.
3. Test whether the two genomes are isomorphic, with nodes matched if their attribute dictionaries are equal and edges likewise. Two different nodes never hold the same selement instance, so different individuals never match.
