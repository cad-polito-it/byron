> This file is part of [**Byron v0.8**](https://pypi.org/project/byron/)\
> Copyright ©️ 2023-26 Giovanni Squillero and Alberto Tonda\
> SPDX-License-Identifier: [Apache-2.0](https://opensource.org/license/apache-2-0/)

# Population.__iter__

Method of `Population`, defined in `src/byron/classes/population.py`.

## Overview

Iterating over a population yields `(index, individual)` pairs, not bare individuals: `for i, ind in population`.

## Pseudocode

```text
return enumerate(self._individuals)  # (1)
```

## Steps

1. Return an enumeration of the internal list. The annotation says it returns a tuple, but it is an iterator of pairs.
