> This file is part of [**Byron v0.8**](https://pypi.org/project/byron/)\
> Copyright ©️ 2023-26 Giovanni Squillero and Alberto Tonda\
> SPDX-License-Identifier: [Apache-2.0](https://opensource.org/license/apache-2-0/)

# FitnessABC.__le__

Method of `FitnessABC`, defined in `src/byron/classes/fitness.py`.

## Overview

`a <= b` means that `a` is not fitter than `b`.

## Pseudocode

```text
return not self.__gt__(other)  # (1)
```

## Steps

1. Return the negation of `>`.
