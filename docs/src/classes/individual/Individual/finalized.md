> This file is part of [**Byron v0.8**](https://pypi.org/project/byron/)\
> Copyright ©️ 2023-26 Giovanni Squillero and Alberto Tonda\
> SPDX-License-Identifier: [Apache-2.0](https://opensource.org/license/apache-2-0/)

# Individual.finalized

Property of `Individual`, defined in `src/byron/classes/individual.py`.

## Overview

Tells whether the individual has been evaluated, i.e., it has a fitness. A finalized individual must not be modified: operators work on clones.

## Pseudocode

```text
return self._fitness is not None  # (1)
```

## Steps

1. Return whether a fitness has been set.
