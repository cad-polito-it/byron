> This file is part of [**Byron v0.8**](https://pypi.org/project/byron/)\
> Copyright ©️ 2023-26 Giovanni Squillero and Alberto Tonda\
> SPDX-License-Identifier: [Apache-2.0](https://opensource.org/license/apache-2-0/)

# Population.__getitem__

Method of `Population`, defined in `src/byron/classes/population.py`.

## Overview

Indexes the population like its list of individuals: `population[0]` is the first individual (the best after `sort`), and slices return lists.

## Pseudocode

```text
return self._individuals[item]  # (1)
```

## Steps

1. Index the internal list.
