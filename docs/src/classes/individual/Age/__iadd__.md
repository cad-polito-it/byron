> This file is part of [**Byron v0.8**](https://pypi.org/project/byron/)\
> Copyright ©️ 2023-26 Giovanni Squillero and Alberto Tonda\
> SPDX-License-Identifier: [Apache-2.0](https://opensource.org/license/apache-2-0/)

# Age.__iadd__

Method of `Age`, defined in `src/byron/classes/individual.py`.

## Overview

Ages by a number of generations: `age += n` increases the apparent age by `n`. The generation of birth does not change. `Individual.aging` uses it.

## Pseudocode

```text
self.apparent_age ← self.apparent_age + generations  # (1)
return self                                           # (2)
```

## Steps

1. Add `generations` to the apparent age.
2. Return the same object, as in-place operators must.
