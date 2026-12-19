> This file is part of [**Byron v0.8**](https://pypi.org/project/byron/)\
> Copyright ©️ 2023-26 Giovanni Squillero and Alberto Tonda\
> SPDX-License-Identifier: [Apache-2.0](https://opensource.org/license/apache-2-0/)

# Individual.id

Property of `Individual`, defined in `src/byron/classes/individual.py`.

## Overview

The unique number of the individual, assigned at creation or at cloning from a process-wide counter.

## Pseudocode

```text
return self._id  # (1)
```

## Steps

1. Return `_id`.
