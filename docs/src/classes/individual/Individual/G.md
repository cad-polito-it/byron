> This file is part of [**Byron v0.8**](https://pypi.org/project/byron/)\
> Copyright ©️ 2023-26 Giovanni Squillero and Alberto Tonda\
> SPDX-License-Identifier: [Apache-2.0](https://opensource.org/license/apache-2-0/)

# Individual.G

Property of `Individual`, defined in `src/byron/classes/individual.py`.

## Overview

A short alias of `genome`: the NetworkX `MultiDiGraph` of the individual. A `TODO` suggests deprecating it.

## Pseudocode

```text
return self._genome  # (1)
```

## Steps

1. Return the genome graph itself, not a copy.
