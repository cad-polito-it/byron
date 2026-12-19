> This file is part of [**Byron v0.8**](https://pypi.org/project/byron/)\
> Copyright ©️ 2023-26 Giovanni Squillero and Alberto Tonda\
> SPDX-License-Identifier: [Apache-2.0](https://opensource.org/license/apache-2-0/)

# FitnessABC.__eq__

Method of `FitnessABC`, defined in `src/byron/classes/fitness.py`.

## Overview

Two fitness values are equal if their difference is not perceivable, according to `is_distinguishable`.

## Pseudocode

```text
return not self.is_distinguishable(other)  # (1)
```

## Steps

1. Return the negation of `is_distinguishable`.
